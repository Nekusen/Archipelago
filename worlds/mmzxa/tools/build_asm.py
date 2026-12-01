#!/usr/bin/env python3
"""Assemble the patch sources (src/asm/*.s) into rom/asm_data.py, the bytes and addresses the patch ships.

Usage, from the package root (needs `pip install keystone-engine capstone`):

  python tools/build_asm.py              # rewrite rom/asm_data.py
  python tools/build_asm.py --check      # exit 1 when rom/asm_data.py is not what the sources give
  python tools/build_asm.py --dis        # also print the disassembly of every block
  python tools/build_asm.py --map        # the caves in address order, with the gap after each one

The source convention is in src/asm/README.md. In short: a file is a preamble followed by blocks
that start with `.org ADDRESS`; a block with `@ was:` lines is a hook over the original
instructions they hold, one without them is a cave in free room; `@ patch: NAME` names the set
the blocks after it belong to and `@ overlay: N` places a block in an overlay; `.global NAME`
shows a label or an `.equ` to the other files and to the patch modules; `@ reserved: START END`
keeps every block out of a stretch of memory that something else fills.

The ARM9 runs ARMv5TE, so an instruction keystone widens to Thumb-2 stops the build.
"""

import argparse
import difflib
import re
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs
from keystone import KS_ARCH_ARM, KS_MODE_LITTLE_ENDIAN, KS_MODE_THUMB, Ks, KsError

PKG = Path(__file__).resolve().parents[1]
ASM_DIR = PKG / "src" / "asm"
OUT = PKG / "rom" / "asm_data.py"

RE_ORG = re.compile(r"^\s*\.org\s+(0x[0-9A-Fa-f]+|\d+)\s*(?:@.*)?$")
RE_WAS = re.compile(r"^\s*@\s*was:\s*([^@]+?)\s*(?:@.*)?$")
RE_PATCH = re.compile(r"^\s*@\s*patch:\s*([A-Za-z_]\w*)\s*$")
RE_OVERLAY = re.compile(r"^\s*@\s*overlay:\s*(\d+)\s*$")
RE_RESERVED = re.compile(r"^\s*@\s*reserved:\s*(0x[0-9A-Fa-f]+)\s+(0x[0-9A-Fa-f]+)\s*$")
RE_GLOBAL = re.compile(r"^\s*\.globa?l\s+([A-Za-z_]\w*)\s*(?:@.*)?$")
RE_LABEL = re.compile(r"^\s*([A-Za-z_]\w*):(.*)$")
RE_EQU = re.compile(r"^\s*\.(?:equ|set)\s+([A-Za-z_]\w*)\s*,")
RE_NAME = re.compile(r"(?<![\w.])[A-Za-z_]\w*")

# Directives that emit nothing; any other one emits data, which is not checked as code
SILENT = {".thumb", ".arm", ".code", ".equ", ".set", ".syntax", ".text", ".thumb_func"}
MARK = "__asm_"
HEX_ROW = 64
ROW_MAX = 120
PASSES = 6
OPERAND_WORDS = {"r%d" % n for n in range(16)} | {"sp", "lr", "pc", "ip", "fp", "sl", "sb", "lsl", "lsr", "asr", "ror"}

# What keystone can emit in Thumb mode that ARMv5TE does not have
WIDE_OK = {"bl", "blx"}
NOT_V5 = {"nop", "yield", "wfe", "wfi", "sev", "cbz", "cbnz", "sxth", "sxtb", "uxth", "uxtb", "rev", "rev16", "revsh",
          "cpsie", "cpsid", "setend"}
RE_IT = re.compile(r"^it[te]{0,3}$")

# One assembler for the whole run, with no option ever set on it: setting any (a symbol
# resolver included) makes keystone read `#40` as 0x40 from then on
KS = Ks(KS_ARCH_ARM, KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN)
RADIX_PROBE = ("movs r0, #10", bytes.fromhex("0a20"))


class BuildError(Exception):
    pass


@dataclass
class Block:
    source: "Source"
    lineno: int
    addr: int
    patch: str
    overlay: int | None
    lines: list[str] = field(default_factory=list)
    was: list[str] = field(default_factory=list)
    names: list[str] = field(default_factory=list)       # the labels it defines, in order
    labels: dict[str, int] = field(default_factory=dict)
    data: list[tuple[int, int]] = field(default_factory=list)
    code: bytes = b""
    vanilla: bytes | None = None

    @property
    def where(self) -> str:
        return "%s:%d (.org 0x%08X)" % (self.source.path.name, self.lineno, self.addr)

    @property
    def end(self) -> int:
        return self.addr + len(self.code)


@dataclass
class Source:
    path: Path
    preamble: list[str] = field(default_factory=list)
    blocks: list[Block] = field(default_factory=list)
    exported: list[str] = field(default_factory=list)
    equs: list[str] = field(default_factory=list)        # its `.equ` lines, wherever they are
    reserved: list[tuple[int, int]] = field(default_factory=list)

    @property
    def constants(self) -> set[str]:
        return {RE_EQU.match(line).group(1) for line in self.equs}


def parse(path: Path) -> Source:
    """Split a file at its `.org` lines, taking the marks the assembler must not see out of the text."""
    source = Source(path)
    patch, overlay = path.stem, None
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        org, was = RE_ORG.match(line), RE_WAS.match(line)
        named, placed, exported = RE_PATCH.match(line), RE_OVERLAY.match(line), RE_GLOBAL.match(line)
        kept = RE_RESERVED.match(line)
        if RE_EQU.match(line):
            source.equs.append(line)
        if kept:
            source.reserved.append((int(kept.group(1), 16), int(kept.group(2), 16)))
        elif org:
            source.blocks.append(Block(source, lineno, int(org.group(1), 0), patch, overlay))
        elif named:
            patch = named.group(1)
        elif placed and source.blocks:
            source.blocks[-1].overlay = int(placed.group(1))
        elif placed:
            overlay = int(placed.group(1))
        elif exported:
            source.exported.append(exported.group(1))
        elif not source.blocks:
            source.preamble.append(line)
        elif was:
            source.blocks[-1].was += [part.strip() for part in was.group(1).split(";")]
        else:
            source.blocks[-1].lines.append(line)
    for block in source.blocks:
        block.names = [m.group(1) for m in map(RE_LABEL.match, block.lines) if m]
    return source


def marked(block: Block) -> tuple[list[str], list[str]]:
    """The block's text with a pair of labels around each data directive, and the names of those labels."""
    text, marks = [], []
    for line in block.lines:
        m = RE_LABEL.match(line)
        rest = m.group(2) if m else line
        if m:
            text.append(m.group(1) + ":")
        word = rest.split(None, 1)[0] if rest.strip() else ""
        if word.startswith(".") and word not in SILENT:
            pair = ["%s%d_%s" % (MARK, len(marks) // 2, side) for side in "se"]
            text += [pair[0] + ":", rest, pair[1] + ":"]
            marks += pair
        else:
            text.append(rest)
    return text, marks


def assemble(text: list[str], addr: int) -> bytes:
    try:
        # the trailing newline matters: keystone rejects a trailing `@` comment without one
        return bytes(KS.asm("\n".join(text) + "\n", addr)[0] or [])
    except KsError as e:
        raise BuildError(str(e)) from None


def operand_names(lines: list[str]) -> list[str]:
    """Every name the operands of the lines mention, registers aside."""
    names = []
    for line in lines:
        code = line.split("@", 1)[0]
        m = RE_LABEL.match(code)
        parts = (m.group(2) if m else code).split(None, 1)
        if len(parts) == 2:
            names += [n for n in RE_NAME.findall(parts[1]) if n.lower() not in OPERAND_WORDS]
    return names


class Program:
    """Every source, with the names each block may use beyond its own."""

    def __init__(self, sources: list[Source]):
        self.sources = sources
        self.blocks = [b for s in sources for b in s.blocks]
        self.shared: dict[str, Block] = {}                # `.global` labels
        self.constants: dict[str, tuple[Source, int]] = {}    # `.global` constants
        owners: dict[str, Path] = {}
        for source in sources:
            for patch in {b.patch for b in source.blocks}:
                if owners.setdefault(patch, source.path) != source.path:
                    raise BuildError("patch `%s` is in %s and in %s" % (patch, owners[patch].name, source.path.name))
            for name in source.exported:
                defined = [b for b in source.blocks if name in b.names]
                if name in self.shared or name in self.constants:
                    raise BuildError("%s: another file already has a `.global %s`" % (source.path.name, name))
                if name in source.constants and not defined:
                    value = assemble([".thumb"] + source.equs + ["        .word   %s" % name], 0)
                    self.constants[name] = (source, struct.unpack("<I", value)[0])
                elif len(defined) == 1:
                    self.shared[name] = defined[0]
                else:
                    raise BuildError("%s: `.global %s` needs one label or `.equ` of that name"
                                     % (source.path.name, name))

    def visible(self, block: Block) -> tuple[dict[str, Block], set[str]]:
        """The labels of other blocks a block may name, and the names too many of them define.

        Its own patch comes first, then the rest of its file, then the `.global` ones.
        """
        own = set(block.names) | block.source.constants
        others = [b for b in block.source.blocks if b is not block]
        found: dict[str, Block] = {}
        taken: set[str] = set()
        for tier in ([b for b in others if b.patch == block.patch], [b for b in others if b.patch != block.patch]):
            owners: dict[str, list[Block]] = {}
            for other in tier:
                for name in other.names:
                    owners.setdefault(name, []).append(other)
            for name, blocks in owners.items():
                if name not in own and name not in taken and len(blocks) == 1:
                    found[name] = blocks[0]
            taken |= set(owners)
        for name, owner in self.shared.items():
            if owner.source is not block.source and name not in own and name not in taken:
                found[name] = owner
        return found, taken - set(found) - own

    def symbols(self, block: Block) -> list[str]:
        """An `.equ` per visible name. A label not measured yet takes any address: only the size matters then."""
        labels, _ = self.visible(block)
        own = set(block.names) | block.source.constants
        lines = [".equ %s, 0x%08X" % (name, owner.labels.get(name, block.addr)) for name, owner in sorted(labels.items())]
        lines += [".equ %s, 0x%X" % (name, value) for name, (source, value) in sorted(self.constants.items())
                  if source is not block.source and name not in own and name not in labels]
        return lines

    def explain(self, block: Block, error: BuildError) -> BuildError:
        """Name the label a failed block asked for, when that is what failed."""
        labels, twice = self.visible(block)
        known = set(block.names) | block.source.constants | set(labels) | set(self.constants)
        missing = sorted({n for n in operand_names(block.lines + block.was) if n not in known})
        if "SYMBOL_MISSING" not in str(error) or not missing:
            return BuildError("%s: %s" % (block.where, error))
        if twice & set(missing):
            return BuildError("%s: more than one block defines `%s`" % (block.where, sorted(twice & set(missing))[0]))
        return BuildError("%s: no label named %s" % (block.where, ", ".join(missing)))

    def measure(self, block: Block) -> None:
        """Assemble the block followed by a table of its labels, which gives their addresses."""
        text, marks = marked(block)
        names = block.names + marks + [MARK + "end"]
        table = ["        .balign 4"] + ["        .word   %s" % name for name in names]
        head = block.source.preamble + self.symbols(block)
        out = assemble(head + text + [MARK + "end:"] + table, block.addr)
        start = len(out) - 4 * len(names)
        found = dict(zip(names, struct.unpack_from("<%dI" % len(names), out, max(start, 0))))
        size = found[MARK + "end"] - block.addr
        if not 0 <= start - size < 4:
            raise BuildError("the block does not end where its text does (a literal pool without `.ltorg`?)")
        block.code = out[:size]
        block.labels = {name: found[name] for name in block.names}
        block.data = [(found[s] - block.addr, found[e] - block.addr) for s, e in zip(marks[::2], marks[1::2])]
        if block.was:
            block.vanilla = assemble(head + block.was, block.addr)
            if len(block.vanilla) != len(block.code):
                raise BuildError("`was:` takes %d bytes and the new code %d" % (len(block.vanilla), len(block.code)))

    def build(self) -> None:
        if assemble([".thumb", RADIX_PROBE[0]], 0) != RADIX_PROBE[1]:
            raise BuildError("this keystone reads `#10` as 0x10: the sources would assemble to other bytes")
        for _ in range(PASSES):
            before = [dict(b.labels) for b in self.blocks]
            for block in self.blocks:
                try:
                    self.measure(block)
                except BuildError as e:
                    raise self.explain(block, e) from None
            if before == [b.labels for b in self.blocks]:
                break
        else:
            raise BuildError("the label addresses do not settle")
        for block in self.blocks:
            check_armv5(block)
        placed = sorted(self.blocks, key=lambda b: (b.overlay is not None, b.overlay or 0, b.addr))
        for k, a in enumerate(placed):
            for b in placed[k + 1:]:
                if b.overlay != a.overlay or b.addr >= a.end:
                    break
                if not may_share(a, b):
                    raise BuildError("%s runs into %s" % (a.where, b.where))
        for source in self.sources:
            for start, end in source.reserved:
                for b in self.blocks:
                    if b.overlay is None and b.addr < end and start < b.end:
                        raise BuildError("%s runs into the room %s reserves (0x%08X to 0x%08X)"
                                         % (b.where, source.path.name, start, end))


def may_share(a: Block, b: Block) -> bool:
    """Two blocks over the same bytes: alternatives of different patches, or a hook over a cave of ours."""
    alternatives = a.patch != b.patch and a.addr == b.addr
    inside = a.addr <= b.addr and b.end <= a.end
    return alternatives or (b.vanilla is not None and inside and a.code[b.addr - a.addr:b.end - a.addr] == b.vanilla)


def check_armv5(block: Block) -> None:
    """Refuse a block whose code holds an instruction the ARM9 does not have."""
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    edges = [0] + [x for pair in sorted(block.data) for x in pair] + [len(block.code)]
    for start, end in zip(edges[::2], edges[1::2]):
        pos = start
        for ins in md.disasm(block.code[start:end], block.addr + start):
            pos += ins.size
            wide = ins.size == 4 and ins.mnemonic not in WIDE_OK
            if wide or ins.mnemonic in NOT_V5 or RE_IT.match(ins.mnemonic):
                raise BuildError("%s: `%s` at 0x%08X is not ARMv5TE (see src/asm/README.md)"
                                 % (block.where, (ins.mnemonic + " " + ins.op_str).strip(), ins.address))
        if pos != end:
            raise BuildError("%s: 0x%08X does not decode as an instruction" % (block.where, block.addr + pos))


def hexlit(data: bytes) -> str:
    if len(data) > 4 and not any(data):
        return "bytes(%d)" % len(data)
    h = data.hex()
    if len(h) <= HEX_ROW:
        return 'bytes.fromhex("%s")' % h
    rows = ['        "%s"' % h[i:i + HEX_ROW] for i in range(0, len(h), HEX_ROW)]
    return "bytes.fromhex(\n%s)" % "\n".join(rows)


def render(program: Program) -> str:
    """The text of rom/asm_data.py."""
    out = ['"""The assembled patch sources. Generated by tools/build_asm.py from src/asm/: edit those and rebuild."""', ""]
    for source in program.sources:
        out += ["", "# src/asm/%s" % source.path.name]
        for patch in dict.fromkeys(b.patch for b in source.blocks):
            blocks = [b for b in source.blocks if b.patch == patch]
            groups = (
                ("HOOKS", "(RAM, vanilla, patched)", [b for b in blocks if b.overlay is None and b.vanilla is not None]),
                ("CAVES", "(RAM, code)", [b for b in blocks if b.overlay is None and b.vanilla is None]),
                ("OVERLAY_HOOKS", "(overlay, RAM, vanilla, patched)",
                 [b for b in blocks if b.overlay is not None and b.vanilla is not None]),
                ("OVERLAY_CAVES", "(overlay, RAM, code)",
                 [b for b in blocks if b.overlay is not None and b.vanilla is None]),
            )
            for suffix, shape, members in groups:
                if not members:
                    continue
                out += ["%s_%s = (" % (patch.upper(), suffix), "    # %s" % shape]
                for b in members:
                    place = ([] if b.overlay is None else ["%d" % b.overlay]) + ["0x%08X" % b.addr]
                    data = ([] if b.vanilla is None else [hexlit(b.vanilla)]) + [hexlit(b.code)]
                    row = "    (%s)," % ", ".join(place + data)
                    if len(row) > ROW_MAX and "\n" not in row:
                        row = "    (%s,\n     %s)," % (", ".join(place), ",\n     ".join(data))
                    out.append(row)
                out.append(")")
    symbols = {name: owner.labels[name] for name, owner in program.shared.items()}
    symbols.update({name: value for name, (_source, value) in program.constants.items()})
    out += ["", "# What the sources export with `.global`", "SYMBOLS = {"]
    out += ['    "%s": 0x%X,' % (name, value) for name, value in sorted(symbols.items())] + ["}"]
    return "\n".join(out) + "\n"


def report(program: Program, dis: bool) -> None:
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for b in program.blocks:
        place = "arm9" if b.overlay is None else "ovl %d" % b.overlay
        print("%-18s %-20s %-7s 0x%08X  %-4s %4d B  %s" % (b.source.path.name, b.patch, place, b.addr,
                                                          "hook" if b.was else "cave", len(b.code), " ".join(b.names)))
        if dis:
            for ins in md.disasm(b.code, b.addr):
                print("    %08X  %-8s %-6s %s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str))


def cave_map(program: Program) -> None:
    """Print the caves of the ARM9 in address order with the room left before the next one."""
    rows = [(b.addr, b.end, b.source.path.name, b.patch) for b in program.blocks
            if b.overlay is None and b.vanilla is None]
    rows += [(start, end, s.path.name, "(reserved)") for s in program.sources for start, end in s.reserved]
    rows.sort()
    for k, (start, end, name, patch) in enumerate(rows):
        after = [row[0] for row in rows[k + 1:] if row[0] >= end]
        covered = any(row[1] > end for row in rows[:k])
        gap = "%5d B free" % (after[0] - end) if after and not covered else ""
        print("0x%08X..0x%08X %5d B  %-18s %-20s %s" % (start, end, end - start, name, patch, gap))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--asm-dir", type=Path, default=ASM_DIR)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--check", action="store_true", help="compare with the file instead of writing it")
    ap.add_argument("--dis", action="store_true", help="print the disassembly of every block")
    ap.add_argument("--map", action="store_true", help="print the caves in address order instead of every block")
    args = ap.parse_args()

    files = sorted(args.asm_dir.glob("*.s"))
    try:
        program = Program([parse(f) for f in files])
        program.build()
    except BuildError as e:
        print("build_asm: %s" % e)
        return 1
    if args.map:
        cave_map(program)
    else:
        report(program, args.dis)
    text = render(program)
    if not args.check:
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print("%s written (%d sources, %d blocks)" % (args.out.name, len(files), len(program.blocks)))
        return 0
    shipped = args.out.read_text(encoding="utf-8").replace("\r\n", "\n") if args.out.exists() else ""
    if shipped == text:
        print("%s is up to date" % args.out.name)
        return 0
    diff = difflib.unified_diff(shipped.splitlines(), text.splitlines(), "shipped", "built", lineterm="", n=1)
    print("\n".join(list(diff)[:40]))
    print("%s is not what src/asm/ gives: run `python tools/build_asm.py` and commit the result" % args.out.name)
    return 1


if __name__ == "__main__":
    sys.exit(main())
