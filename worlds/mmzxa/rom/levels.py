"""Level file edits: the ladder of Hunter's Camp 2 (option camp_ladder).

A level file is a small container of sections: the first one (LZ10) holds the metatile
definitions, their collision and the screens of every layer as 16x12 grids of metatile ids; the
second one holds the graphics parts the game loads into VRAM by camera zone; the third, the
palettes of every part. The ladder is drawn with copies of the camp's own ladder pieces, so
nothing else in the room moves.
"""

import hashlib
import struct

from ..apnds import lz
from . import nds, lz10

CAMP2_FILE_ID = 154  # d02.bin
CAMP2_SHA256 = "4e7254d6f0116a41df37efcaf1124e2957bf6d52057fab43057cd05530083038"
LEVEL_LZ10 = 0x80  # section flag: LZ10 compressed
LEVEL_SECTIONS = 7
SCREEN_COLS = 16
SCREEN_BYTES = SCREEN_COLS * 12 * 2
METATILE_LEN = 8  # four tile words: top left, top right, bottom left, bottom right
COLLISION_LEN = 2
TILE_LEN = 64  # 8 bpp tiles
TILE_MASK = 0x3FF  # tile index inside a tile word; flips and palette above it
PALETTE_SHIFT = 12
PART_HEADER_LEN = 0x14
PART_LZ10 = 0x20000  # header flag: the part is LZ10 compressed on its own
PART_END_BIAS = 0xC  # the end field counts from 12 bytes into its header
WINDOW_HALF = 0x8000  # bytes of each half of the 64 KB window of the game layer
COLOUR_LEN = 2  # BGR555
COLOUR_MASK = 0x1F

# The ladder pieces are the camp's own metatiles (plates, head, rungs), but their tiles live in a
# window half that holds a different part in the left half of the room, and the ladder is seen from
# both halves: the tiles are copied into slots both parts leave unused, with the colours matched to
# each part's palette, and the pieces are redefined on those slots.
LADDER_PIECES = {
    "plate_left": 1020,
    "head": 1021,
    "plate_right": 1102,
    "top_rung": 1037,
    "rung": 1053,
    "rung_a": 1069,
    "rung_b": 1085,
}
LADDER_SLOTS = (982, 983, 984, 985, 990, 991, 992, 993, 998, 999, 1000, 1001)
LADDER_PARTS = (1, 2)  # right half of the room, left half of the room
LADDER_PALETTE = 4  # palette slot of every ladder tile, defined by both parts
# (screen of the game layer, row, column, piece, what the cell holds in the vanilla level): the
# platform top sits at the foot of the ledge's steps and the lowest rung covers the floor's trim,
# as the camp's other ladders do; the screen is used once, by this stretch of the game layer
LADDER_COLUMN = 9  # x 1168..1184
LADDER_CELLS = (
    (22, 1, LADDER_COLUMN - 1, "plate_left", 0),
    (22, 1, LADDER_COLUMN, "head", 0),
    (22, 1, LADDER_COLUMN + 1, "plate_right", 0),
    (22, 1, LADDER_COLUMN + 2, "plate_right", 464),
    (22, 2, LADDER_COLUMN, "top_rung", 0),
    (22, 3, LADDER_COLUMN, "rung", 0),
    (22, 4, LADDER_COLUMN, "rung_a", 0),
    (22, 5, LADDER_COLUMN, "rung_b", 0),
    (22, 6, LADDER_COLUMN, "rung", 381),
)


def split_level(data: bytes) -> tuple[list[int], list[bytes]]:
    """(flags of every section, raw bytes of every section) of a level file."""
    n = struct.unpack_from("<I", data, 0)[0]
    entries = [struct.unpack_from("<I", data, 4 + 4 * i)[0] for i in range(n)]
    offsets = [e & 0xFFFFFF for e in entries] + [len(data)]
    return [e >> 24 for e in entries], [bytes(data[offsets[i] : offsets[i + 1]]) for i in range(n)]


def join_level(flags: list[int], sections: list[bytes]) -> bytes:
    """The level file back from its sections, each one on a 4-byte boundary."""
    n = len(sections)
    header_len = 4 + 4 * n + 4
    out = bytearray(header_len)
    offsets = []
    for sec in sections:
        while len(out) % 4:
            out.append(0)
        offsets.append(len(out))
        out += sec
    struct.pack_into("<I", out, 0, n)
    for i in range(n):
        struct.pack_into("<I", out, 4 + 4 * i, offsets[i] | (flags[i] << 24))
    struct.pack_into("<I", out, 4 + 4 * n, len(out))
    return bytes(out)


def unpack_section(flags: int, section: bytes) -> bytes:
    return lz.decompress(section) if flags & LEVEL_LZ10 else section


def pack_section(flags: int, section: bytes) -> bytes:
    return lz10.compress(section) if flags & LEVEL_LZ10 else section


class Level:
    """The first section: metatiles, their collision and the screens."""

    def __init__(self, data: bytes) -> None:
        self.mt_off, self.col_off, self.scr_off = struct.unpack_from("<III", data, 0)
        self.count = (self.col_off - self.mt_off) // METATILE_LEN
        self.metatiles = bytearray(data[self.mt_off : self.mt_off + self.count * METATILE_LEN])
        self.collision = bytearray(data[self.col_off : self.col_off + self.count * COLLISION_LEN])
        self.gap = data[self.col_off + self.count * COLLISION_LEN : self.scr_off]
        self.screens = bytearray(data[self.scr_off :])

    def pack(self) -> bytes:
        col_off = self.mt_off + len(self.metatiles)
        scr_off = col_off + len(self.collision) + len(self.gap)
        return (
            struct.pack("<III", self.mt_off, col_off, scr_off)
            + bytes(self.metatiles)
            + bytes(self.collision)
            + self.gap
            + bytes(self.screens)
        )

    def words(self, mt: int) -> list[int]:
        return list(struct.unpack_from("<4H", self.metatiles, mt * METATILE_LEN))

    def add_metatile(self, words: list[int], collision: bytes) -> int:
        """Append a metatile; its id."""
        self.metatiles += struct.pack("<4H", *words)
        self.collision += collision
        self.count += 1
        return self.count - 1

    def cell_offset(self, screen: int, row: int, column: int) -> int:
        return screen * SCREEN_BYTES + (row * SCREEN_COLS + column) * 2

    def cell(self, screen: int, row: int, column: int) -> int:
        return struct.unpack_from("<H", self.screens, self.cell_offset(screen, row, column))[0]

    def set_cell(self, screen: int, row: int, column: int, mt: int) -> None:
        struct.pack_into("<H", self.screens, self.cell_offset(screen, row, column), mt)


class Parts:
    """The second section: the graphics parts and their headers."""

    def __init__(self, data: bytes) -> None:
        table = struct.unpack_from("<I", data, 0)[0]
        self.headers = []
        self.parts = []
        for i in range(table // PART_HEADER_LEN):
            base = i * PART_HEADER_LEN
            start, size, flags, end, tail = struct.unpack_from("<5I", data, base)
            self.headers.append([size, flags, tail])
            self.parts.append(bytes(data[base + start : base + end + PART_END_BIAS]))

    def pack(self) -> bytes:
        n = len(self.parts)
        out = bytearray(n * PART_HEADER_LEN)
        for i, (part, (size, flags, tail)) in enumerate(zip(self.parts, self.headers)):
            base = i * PART_HEADER_LEN
            start = len(out)
            out += part
            struct.pack_into(
                "<5I", out, base, start - base, size & ~0xFFFF | len(part), flags, len(out) - base - PART_END_BIAS, tail
            )
        return bytes(out)

    def raw(self, i: int) -> bool:
        return not self.headers[i][1] & PART_LZ10


def part_palette(palettes: bytes, part: int, slot: int) -> list[tuple[int, int, int]]:
    """The colours (5-bit components) a part defines for a palette slot."""
    off = struct.unpack_from("<I", palettes, 4 + 4 * part)[0]
    pairs = struct.unpack_from("<I", palettes, off)[0]
    entries = [struct.unpack_from("<II", palettes, off + 4 + 8 * k) for k in range(pairs + 1)]
    starts = sorted({ptr for _, ptr in entries if ptr})
    for s, ptr in entries[:pairs]:
        if s != slot:
            continue
        end = min([p for p in starts if p > ptr] + [len(palettes) - off])
        raw = palettes[off + ptr : off + end]
        return [
            (c & COLOUR_MASK, (c >> 5) & COLOUR_MASK, (c >> 10) & COLOUR_MASK)
            for c in struct.unpack_from("<%dH" % (len(raw) // COLOUR_LEN), raw)
        ]
    raise ValueError("MMZXA: part %d of Hunter's Camp 2 does not define palette %d" % (part, slot))


def colour_remap(source: list, target: list, used: set[int]) -> bytes:
    """Index 0 stays 0 (transparent); every other index goes to the nearest colour of `target`."""
    table = bytearray(256)
    for i in used:
        if i == 0 or i >= len(source):
            continue
        r, g, b = source[i]
        best = min(
            range(1, len(target)),
            key=lambda k: (target[k][0] - r) ** 2 + (target[k][1] - g) ** 2 + (target[k][2] - b) ** 2,
        )
        table[i] = best
    return bytes(table)


def ladder_tiles(level: Level) -> dict[int, int]:
    """Vanilla tile index -> the slot it is copied to, for every tile of the ladder pieces."""
    tiles = sorted({w & TILE_MASK for mt in LADDER_PIECES.values() for w in level.words(mt)})
    first = WINDOW_HALF // TILE_LEN
    if len(tiles) > len(LADDER_SLOTS) or tiles[0] < first or tiles[-1] >= 2 * first:
        raise ValueError("MMZXA: the ladder pieces of Hunter's Camp 2 do not use the tiles expected")
    return dict(zip(tiles, LADDER_SLOTS))


def ladder_cells(level: Level, placed: bool = False) -> list[tuple[int, int, int, str]]:
    """(screen, row, column, piece) of every ladder cell, checked against the vanilla level or,
    with `placed`, against the ladder's own metatiles."""
    out = []
    for screen, row, column, piece, vanilla in LADDER_CELLS:
        cur = level.cell(screen, row, column)
        want = level.count - len(LADDER_PIECES) + list(LADDER_PIECES).index(piece) if placed else vanilla
        if cur != want:
            raise ValueError(
                "MMZXA: Hunter's Camp 2 is not the level expected (metatile %d at screen %d, row %d, column %d)"
                % (cur, screen, row, column)
            )
        out.append((screen, row, column, piece))
    return out


def add_ladder(level: Level, parts: Parts, palettes: bytes) -> None:
    """The ladder in the game layer, drawn by both parts of the window's upper half."""
    slots = ladder_tiles(level)
    cells = ladder_cells(level)
    right, left = LADDER_PARTS
    if not (parts.raw(right) and parts.raw(left)):
        raise ValueError("MMZXA: the graphics parts of Hunter's Camp 2 are not stored as expected")
    source = bytearray(parts.parts[right])
    other = bytearray(parts.parts[left])
    other += bytes(WINDOW_HALF - len(other))
    used = set()
    for tile in slots:
        used |= set(source[(tile - WINDOW_HALF // TILE_LEN) * TILE_LEN :][:TILE_LEN])
    remap = colour_remap(
        part_palette(palettes, right, LADDER_PALETTE), part_palette(palettes, left, LADDER_PALETTE), used
    )
    for tile, slot in slots.items():
        src = (tile - WINDOW_HALF // TILE_LEN) * TILE_LEN
        dst = (slot - WINDOW_HALF // TILE_LEN) * TILE_LEN
        pixels = bytes(source[src : src + TILE_LEN])
        source[dst : dst + TILE_LEN] = pixels
        other[dst : dst + TILE_LEN] = bytes(remap[p] for p in pixels)
    parts.parts[right], parts.parts[left] = bytes(source), bytes(other)
    ids = {}
    for name, mt in LADDER_PIECES.items():
        words = []
        for w in level.words(mt):
            if w >> PALETTE_SHIFT != LADDER_PALETTE:
                raise ValueError("MMZXA: a ladder piece of Hunter's Camp 2 does not use the expected palette")
            words.append(w & ~TILE_MASK | slots[w & TILE_MASK])
        ids[name] = level.add_metatile(words, bytes(level.collision[mt * COLLISION_LEN : (mt + 1) * COLLISION_LEN]))
    for screen, row, column, piece in cells:
        level.set_cell(screen, row, column, ids[piece])


def camp2_with_ladder(data: bytes) -> bytes:
    """The d02.bin file with the ladder, from the vanilla file."""
    flags, sections = split_level(data)
    if len(sections) != LEVEL_SECTIONS:
        raise ValueError("MMZXA: Hunter's Camp 2 does not have the sections expected")
    level = Level(unpack_section(flags[0], sections[0]))
    parts = Parts(unpack_section(flags[1], sections[1]))
    add_ladder(level, parts, unpack_section(flags[2], sections[2]))
    sections[0] = pack_section(flags[0], level.pack())
    sections[1] = pack_section(flags[1], parts.pack())
    return join_level(flags, sections)


def ladder_placed(data: bytes) -> bool:
    """Whether a d02.bin file already carries the ladder."""
    try:
        flags, sections = split_level(data)
        ladder_cells(Level(unpack_section(flags[0], sections[0])), placed=True)
        return True
    except (ValueError, IndexError, struct.error):
        return False


def patch_camp_ladder(rom: bytearray) -> None:
    """Put the ladder in Hunter's Camp 2; a ROM patched before is left alone."""
    data = nds.file_bytes(rom, CAMP2_FILE_ID)
    if hashlib.sha256(data).hexdigest() != CAMP2_SHA256:
        if ladder_placed(data):
            return
        raise ValueError("MMZXA: Hunter's Camp 2 (file %d) is not the level of the supported ROM" % CAMP2_FILE_ID)
    nds.replace_file(rom, CAMP2_FILE_ID, camp2_with_ladder(data))
