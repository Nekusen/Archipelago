"""Patches on the sprite engine: the AP icon set kept resident, pickups drawn as the item
they hold, and the guard that keeps the drawers alive."""

import struct

from ..assets import read as read_asset
from . import icons
from .icons import ICON_SET, set_slices
from . import asm_data
from .arm9 import Arm9, write_blocks
from .nds import FAT_ENTRY_LEN, FILE_ALIGN_MASK, NDS_HDR_FAT, NDS_HDR_FAT_SIZE, NDS_HDR_ROM_SIZE
from .pickups import in_caves

# AP icon set: pickups are drawn as the item placed there. icons.py builds the set from the
# player's ROM; it goes into obj_fnt/obj_dat as ICON_SET and is made resident like the item
# atlas, set 1: a five-entry resident list and a boot cave that uploads set 1 and registers the
# AP set with a palette of its own. Which item a pickup shows comes from the pickup table.
ICON_FNT_FILE_ID, ICON_DAT_FILE_ID = 275, 274  # NitroFS ids of obj_fnt.bin, obj_dat.bin
ICON_NEXT_FILE_ID = 276  # the file after obj_fnt.bin, which makes room for it
ICON_SET_PATCH = asm_data.ICON_BOOT_HOOKS
ICON_SET_CAVES = asm_data.ICON_BOOT_CAVES
assert asm_data.SYMBOLS["AP_SET"] == ICON_SET

# Icon caves: LOOKUP jumps to the pickup table's lookup; ATTACH and ANIM replace
# the graphics calls of the three pickup inits.
ITEM_ICON_PATCH = asm_data.ITEM_ICONS_HOOKS
ITEM_ICON_CAVES = asm_data.ITEM_ICONS_CAVES

# RETRY: a pickup born while the icons were switched off keeps its vanilla look;
# re-attach every frame once a code resolves. The refill site belongs to the
# mailbox cave, so RETRY chains on that cave's call.
ICON_RETRY_PATCH = asm_data.ICON_RETRY_HOOKS
ICON_RETRY_CAVES = asm_data.ICON_RETRY_CAVES
ICON_RETRY_CHAIN = asm_data.ICON_RETRY_CHAIN_HOOKS

# Sprite guard: when the registrar rejects a set (palette or tile budget exhausted) eight
# drawers dereference a null slot record and data abort. The cave skips the read.
SPRITE_GUARD_PATCH = asm_data.SPRITEGUARD_HOOKS
SPRITE_GUARD_CAVES = asm_data.SPRITEGUARD_CAVES


def patch_icon_set(arm9: Arm9) -> None:
    """Keep the AP icon set resident: a fifth entry in the resident list and its upload at boot."""
    assert in_caves(ICON_SET_CAVES)
    write_blocks(arm9, ICON_SET_PATCH, ICON_SET_CAVES)


def patch_item_icons(arm9: Arm9) -> None:
    """Draw pickups as the item placed there: LOOKUP, ATTACH and ANIM caves on the three pickup inits."""
    assert in_caves(ITEM_ICON_CAVES)
    write_blocks(arm9, ITEM_ICON_PATCH, ITEM_ICON_CAVES)


def patch_icon_retry(arm9: Arm9) -> None:
    """Re-attach the icon every frame to a pickup born before its code could resolve."""
    assert in_caves(ICON_RETRY_CAVES)
    write_blocks(arm9, ICON_RETRY_PATCH + ICON_RETRY_CHAIN, ICON_RETRY_CAVES)


def patch_sprite_guard(arm9: Arm9) -> None:
    """Skip a sprite whose set got no VRAM slot instead of reading through a null record."""
    assert in_caves(SPRITE_GUARD_CAVES)
    write_blocks(arm9, SPRITE_GUARD_PATCH, SPRITE_GUARD_CAVES)


def _insert_set(blob: bytes, setno: int, block: bytes) -> bytes:
    """Insert `block` as the empty set `setno` of an obj_fnt/obj_dat container; a container that
    already holds it is returned as is."""
    offs = set_slices(blob)
    if offs[-1] != len(blob):
        raise ValueError("MMZXA: unexpected offset table in the sprite set file")
    block = block + bytes((-len(block)) % 4)
    if blob[offs[setno] : offs[setno + 1]] == block:
        return blob
    if offs[setno] != offs[setno + 1]:
        raise ValueError("MMZXA: sprite set %d is not empty" % setno)
    new = bytearray(blob[:4])
    for i, off in enumerate(offs):
        new += struct.pack("<I", off + (len(block) if i > setno else 0))
    new += blob[4 + len(offs) * 4 : offs[setno]] + block + blob[offs[setno] :]
    return bytes(new)


def _fat_entry(rom: bytearray, fid: int) -> tuple[int, int]:
    fat = struct.unpack_from("<I", rom, NDS_HDR_FAT)[0]
    return struct.unpack_from("<II", rom, fat + fid * FAT_ENTRY_LEN)


def _set_fat_entry(rom: bytearray, fid: int, start: int, end: int) -> None:
    fat = struct.unpack_from("<I", rom, NDS_HDR_FAT)[0]
    struct.pack_into("<II", rom, fat + fid * FAT_ENTRY_LEN, start, end)


def install_icon_set(rom: bytearray) -> None:
    """Insert the AP icon set into obj_dat/obj_fnt.

    The padding at the end of the ROM takes obj_dat.bin and the file that follows obj_fnt.bin,
    and obj_fnt.bin, too large for the padding, grows in place into the room that file leaves.
    The ROM keeps its size and every other file its offset.
    """
    fat = struct.unpack_from("<I", rom, NDS_HDR_FAT)[0]
    fatsize = struct.unpack_from("<I", rom, NDS_HDR_FAT_SIZE)[0]
    files = {
        fid: bytes(rom[slice(*_fat_entry(rom, fid))]) for fid in (ICON_DAT_FILE_ID, ICON_FNT_FILE_ID, ICON_NEXT_FILE_ID)
    }
    fnt_block, dat_block = icons.build_icon_set(files[ICON_FNT_FILE_ID], files[ICON_DAT_FILE_ID], read_asset)
    new_fnt = _insert_set(files[ICON_FNT_FILE_ID], ICON_SET, fnt_block)
    new_dat = _insert_set(files[ICON_DAT_FILE_ID], ICON_SET, dat_block)
    if new_fnt == files[ICON_FNT_FILE_ID] and new_dat == files[ICON_DAT_FILE_ID]:
        return  # a ROM patched before
    used = max(struct.unpack_from("<II", rom, fat + k * FAT_ENTRY_LEN)[1] for k in range(fatsize // FAT_ENTRY_LEN))
    cur = (used + FILE_ALIGN_MASK) & ~FILE_ALIGN_MASK
    fnt_start, _fnt_end = _fat_entry(rom, ICON_FNT_FILE_ID)
    next_start, next_end = _fat_entry(rom, ICON_NEXT_FILE_ID)
    if next_start < fnt_start or fnt_start + len(new_fnt) > next_end:
        raise ValueError("MMZXA: obj_fnt.bin cannot grow into the file after it")
    for fid, data in ((ICON_DAT_FILE_ID, new_dat), (ICON_NEXT_FILE_ID, files[ICON_NEXT_FILE_ID])):
        end = cur + len(data)
        if end > len(rom) or any(b not in (0x00, 0xFF) for b in rom[cur:end]):
            raise ValueError("MMZXA: no free padding to relocate file %d" % fid)
        rom[cur:end] = data
        _set_fat_entry(rom, fid, cur, end)
        cur = (end + FILE_ALIGN_MASK) & ~FILE_ALIGN_MASK
    rom[fnt_start : fnt_start + len(new_fnt)] = new_fnt
    rom[fnt_start + len(new_fnt) : next_end] = bytes(next_end - fnt_start - len(new_fnt))
    _set_fat_entry(rom, ICON_FNT_FILE_ID, fnt_start, fnt_start + len(new_fnt))
    struct.pack_into("<I", rom, NDS_HDR_ROM_SIZE, cur)
