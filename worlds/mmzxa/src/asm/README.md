# Assembly sources of the ROM patches

Every code patch the world applies to Mega Man ZX Advent (USA) is written here, as commented
Thumb (ARMv5TE, little endian) assembly. These files are the only place where patch bytes and
their addresses are written by hand: `tools/build_asm.py` assembles them into
`rom/asm_data.py`, and the modules of `rom/` read everything from there.

## Changing a patch

1. Edit the `.s` file, or add one.
2. Run the build from the package root: `python tools/build_asm.py`.
3. Commit the `.s` file and `rom/asm_data.py` together.

The build needs `pip install keystone-engine capstone` and no ROM. Neither library is part of
the world, and this folder and `tools/` are left out of the `.apworld` (see `.apignore`);
`rom/asm_data.py` is what ships. It is never edited by hand, nor run through a formatter (the
world's `ruff.toml` leaves `rom/` out): `--check` compares it with the build byte for byte.

Other ways to run the build:

    python tools/build_asm.py --check    # compare instead of writing
    python tools/build_asm.py --dis      # the disassembly of every block
    python tools/build_asm.py --map      # the caves in address order, with the room left after each

## Layout of a file

A file starts with a header that says what the patch is for, then a preamble (`.thumb`, the
`.equ` constants, the `.global` names), then blocks. A block starts at `.org ADDRESS`, the RAM
address its code is written to, and runs to the next `.org`.

    .equ    lives_sub,          0x0201F004

            .org    0x0200658C
    @ respawn routine (r0 = player, r1 = 1)
    @ was:  bl      lives_sub
            bl      count_death

            .org    0x021A2E34
    count_death:
            mov     r2, pc
            ...
            bx      lr

**Hooks.** A block with `@ was:` lines replaces code of the game. The lines hold the original
instructions, one per line or several separated by `;`, and are assembled too: they must take
exactly the room of the new code. The patcher refuses to write unless it finds those bytes, which
is what stops it on a wrong ROM. Data is written with its directive (`@ was: .word 574`).

**Caves.** A block without `@ was:` is new code or data in free room, which must be zero in the
ROM. `.space N` reserves bytes the game or the client fill at run time.

**Labels.** A label can be used from every block of its file, so a hook reaches its cave with
`bl count_death`. `.global NAME` in the preamble shows a label, or an `.equ` constant, to the
other files and to Python.

**`@ patch: NAME`** names the set the blocks after it belong to, up to the next such line. The
blocks before the first one belong to a set named after the file. A set is what a module applies
as a unit, so a file whose blocks answer to different options has one per option. Two blocks may
start at the same address when they belong to different sets: only one of them is ever written.

**`@ overlay: N`** after an `.org` places that block in overlay N instead of the ARM9. Before the
first `.org` it places every block of the file.

**`@ reserved: START END`** marks memory that does not come from these sources, such as the
pickup table that `rom/table.py` builds. No block may reach into it.

## What the build writes

For each set, in `rom/asm_data.py`:

| Name | Rows | From |
|---|---|---|
| `NAME_HOOKS` | `(RAM, vanilla, patched)` | hooks in the ARM9 |
| `NAME_CAVES` | `(RAM, code)` | caves in the ARM9 |
| `NAME_OVERLAY_HOOKS` | `(overlay, RAM, vanilla, patched)` | hooks in an overlay |
| `NAME_OVERLAY_CAVES` | `(overlay, RAM, code)` | caves in an overlay |

and one `SYMBOLS` dictionary with the address or value of every `.global` name. A module takes
its rows by name and decides when they apply:

    INFINITE_LIVES_PATCH = asm_data.LIVES_HOOKS
    DEATH_COUNT_RAM = asm_data.SYMBOLS["death_count"]

## What stops the build

- an instruction the ARM9 cannot run (see below);
- a name no block defines, or one that two blocks of the same set define;
- `@ was:` lines that take more or less room than the new code;
- two blocks over the same bytes, or a block inside reserved memory. A hook may sit inside a
  cave of ours when its `@ was:` is what the cave has there;
- a `ldr rX, =value` whose literal pool has no `.ltorg` (or `.pool`) after it in the block;
- a `.global` name that two files export.

## Writing for the ARM9 with keystone

keystone assembles for newer cores unless told otherwise in the source, and the ARM9 only runs
Thumb-1. The build reports the instruction and its line; these are the usual ones:

- `nop` is a Thumb-2 instruction: write `mov r8, r8`.
- An immediate that does not fit (`ldrb r0, [r1, #40]`, `adds r0, #300`) is widened to a 4-byte
  instruction: load the value into a register first.
- `ldr rX, label` is sometimes widened, mostly after a shift by register in the same block:
  write the load as `ldr rX, [pc, #n]`, or use `ldr rX, =value` with a `.ltorg`.
- A shift count that names an `.equ` widens every later literal load: write the count as a number.
- Literal pools written by hand must fall on a word: pad with `mov r8, r8`.

Numbers are decimal unless they start with `0x`.

## Room for caves

Caves live in the code stretch of the pickup table section, 0x021A2540 to 0x021A2E40, which
is nearly full, and in what the notice section has left before its mailbox at 0x021A3D00.
`--map` shows what is taken.
