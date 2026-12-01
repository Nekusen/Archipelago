"""Room overlays: one is read out of the ROM, patched like the ARM9 (and grown when a patch needs room) and written back in place."""

import struct

from . import blz, nds
from ..apnds import lz

# One entry per overlay in the ARM9 overlay table the header points at
OVERLAY_ENTRY_LEN = 0x20
OVERLAY_ENTRY_RAM = 0x04  # u32 RAM address
OVERLAY_ENTRY_RAM_SIZE = 0x08  # u32 size once decompressed
OVERLAY_ENTRY_FILE = 0x18  # u32 NitroFS file id
OVERLAY_ENTRY_FLAGS = 0x1C  # u32: compressed size in the low 24 bits, then the compressed bit
OVERLAY_COMPRESSED = 1 << 24
OVERLAY_SIZE_MASK = 0xFFFFFF


class Overlay:
    """A room overlay decompressed, with the same write guard as the ARM9 image."""

    def __init__(self, rom: bytearray, index: int):
        self.rom = rom
        self.index = index
        table = struct.unpack_from("<I", rom, nds.NDS_HDR_OVERLAYS9)[0]
        self.entry = table + index * OVERLAY_ENTRY_LEN
        self.ram = struct.unpack_from("<I", rom, self.entry + OVERLAY_ENTRY_RAM)[0]
        self.ram_size = struct.unpack_from("<I", rom, self.entry + OVERLAY_ENTRY_RAM_SIZE)[0]
        self.file_id = struct.unpack_from("<I", rom, self.entry + OVERLAY_ENTRY_FILE)[0]
        flags = struct.unpack_from("<I", rom, self.entry + OVERLAY_ENTRY_FLAGS)[0]
        self.compressed = bool(flags & OVERLAY_COMPRESSED)
        data = nds.file_bytes(rom, self.file_id)
        if self.compressed:
            data, rem = lz.decompress_code(data, len(data))
            if rem:
                raise ValueError("MMZXA: unexpected data after the compressed overlay %d" % index)
        if len(data) != self.ram_size:
            raise ValueError(
                "MMZXA: overlay %d decompresses to %d bytes, not %d. Wrong ROM?" % (index, len(data), self.ram_size)
            )
        self.code = bytearray(data)

    def read(self, ram: int, size: int) -> bytes:
        """The `size` bytes at RAM address `ram`."""
        if not self.ram <= ram < ram + size <= self.ram + self.ram_size:
            raise ValueError("MMZXA: 0x%08X is outside overlay %d" % (ram, self.index))
        return bytes(self.code[ram - self.ram : ram - self.ram + size])

    def grow(self, size: int) -> None:
        """Extend the overlay with zeros up to `size` bytes in RAM; one already that long is left alone."""
        size = (size + 3) & ~3
        if size > self.ram_size:
            self.code += bytes(size - self.ram_size)
            self.ram_size = size

    def write(self, ram: int, new: bytes, orig: bytes) -> None:
        """Write `new` at RAM address `ram` when the bytes there are `orig`, the vanilla ones, or already `new`."""
        cur = self.read(ram, len(new))
        if cur == new:
            return
        if cur != orig:
            raise ValueError(
                "MMZXA: unexpected bytes at 0x%08X of overlay %d (%s, expected %s). Wrong ROM?"
                % (ram, self.index, cur.hex(), orig.hex())
            )
        off = ram - self.ram
        self.code[off : off + len(new)] = new

    def store(self) -> None:
        """Put the overlay back: in its own slot when the new file fits there, else in the free padding."""
        data = bytes(self.code)
        if self.compressed:
            data = blz.compress(data)
            if data is None:
                raise ValueError("MMZXA: overlay %d no longer compresses" % self.index)
        fat = struct.unpack_from("<I", self.rom, nds.NDS_HDR_FAT)[0]
        start, end = struct.unpack_from("<II", self.rom, fat + self.file_id * nds.FAT_ENTRY_LEN)
        if len(data) <= end - start:
            self.rom[start : start + len(data)] = data
            struct.pack_into("<II", self.rom, fat + self.file_id * nds.FAT_ENTRY_LEN, start, start + len(data))
        else:
            nds.relocate_file(self.rom, self.file_id, data)
        flags = (OVERLAY_COMPRESSED if self.compressed else 0) | (len(data) & OVERLAY_SIZE_MASK)
        struct.pack_into("<I", self.rom, self.entry + OVERLAY_ENTRY_FLAGS, flags)
        struct.pack_into("<I", self.rom, self.entry + OVERLAY_ENTRY_RAM_SIZE, self.ram_size)


def one_overlay(hooks) -> tuple[int, list[tuple[int, bytes, bytes]]]:
    """The overlay that `(overlay, RAM, vanilla, patched)` rows share, and the rows without it."""
    (overlay,) = {row[0] for row in hooks}
    return overlay, [tuple(row[1:]) for row in hooks]


def patch_overlay(rom: bytearray, index: int, sites, size: int | None = None) -> None:
    """Apply `(RAM, vanilla, patched)` writes to overlay `index`, grown to `size` bytes first, and store it."""
    overlay = Overlay(rom, index)
    if size is not None:
        overlay.grow(size)
    for ram, orig, new in sites:
        overlay.write(ram, new, orig)
    overlay.store()
