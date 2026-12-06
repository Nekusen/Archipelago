"""The pickup table: which pickups stand for a location and which item each one shows, baked per seed.

The table travels in the .apmmzxa and becomes an autoload section the boot code places in
free RAM, next to two bitmaps: `checked`, written by the client for the locations the server
already has, and `collected`, written by the game when a refill is taken. The icon, PICKUP_AP
and mailbox caves call the routines at the start of the section, so the game draws the icons
and remembers a pickup with no client attached.
"""

import struct

from ..data.items import CHIPS, FORMS, ITEMS, KEYS
from ..data.locations import LOCATIONS, PICKUPS
from ..data.rooms import ROOMS
from . import asm_data
from .icons import ICON_CODES

# The routines: lookup(entity) -> animation of the AP set or -1, gate(entity) -> 1 for a pending
# location, collect(entity) -> sets the entity's bit in `collected`. The icon, PICKUP_AP and
# mailbox caves jump here. They open the section, so their address is the section's.
((PICKUP_TABLE_ADDR, PICKUP_TABLE_CODE),) = asm_data.PICKUP_TABLE_CAVES

# Section layout, as offsets from PICKUP_TABLE_ADDR. The section sits in a gap between two
# groups of overlays that the game never reads or writes; the gap ends at the next group's
# base and its last stretch belongs to the notice section (rom/ui.py).
FREE_GAP_END = 0x021A3E00
NOTICE_SECTION_LEN = 0x200
PICKUP_TABLE_END = FREE_GAP_END - NOTICE_SECTION_LEN
CODE_MAX = 0x100  # the routines come first
CAVES_OFF = 0x100  # the caves of every patch module that needs one
CAVES_END = 0xA00
FLAGS_OFF = 0xA00  # u8: 1 = icons off, written by the client
CHECKED_OFF = 0xA04  # u8[BITMAP_LEN] by slot: the server has the location, written by the client
COLLECTED_OFF = 0xA44  # u8[BITMAP_LEN] by slot: the pickup was taken since boot, written by the game
INDEX_OFF = 0xA84  # u16[INDEX_LEVELS + 1]: first entry of each level
INDEX_LEVELS = 67
ENTRIES_OFF = 0xB10  # entries of ENTRY_LEN bytes, sorted by level then coords index
ENTRY_LEN = 4  # coords index, icon code, then a halfword: slot in the low 12 bits, flags above
ENTRY_SLOT_BITS = 12
ENTRY_RESPAWNS = 0x1  # flags bit 0: a refill, back on every visit
BITMAP_LEN = 64
MAX_SLOTS = 8 * BITMAP_LEN
MAX_ENTRIES = (PICKUP_TABLE_END - PICKUP_TABLE_ADDR - ENTRIES_OFF) // ENTRY_LEN

# The routines were assembled against this layout
assert [
    asm_data.SYMBOLS[name] - PICKUP_TABLE_ADDR
    for name in ("PICKUP_FLAGS", "PICKUP_CHECKED", "PICKUP_COLLECTED", "PICKUP_INDEX", "PICKUP_ENTRIES")
] == [FLAGS_OFF, CHECKED_OFF, COLLECTED_OFF, INDEX_OFF, ENTRIES_OFF]

# Every physical location in id order; its slot numbers the two bitmaps.
PICKUP_SLOTS: dict[str, int] = {
    name: slot
    for slot, name in enumerate(
        sorted((n for n, v in LOCATIONS.items() if v.index is not None), key=lambda n: LOCATIONS[n].id)
    )
}
assert len(PICKUP_SLOTS) <= min(MAX_SLOTS, 1 << ENTRY_SLOT_BITS)

# Items with their own sprite in the AP graphics set: the forms, the keys and the chips by their
# name, the upgrades and the goal's Secret Disk as the pickup of the game they stand for. Any other
# item is drawn as the Archipelago logo of its classification, like an item of another world.
ICON_BY_ITEM: dict[str, str] = {name: name for name in (*FORMS, *KEYS, *CHIPS) if name in ICON_CODES}
ICON_BY_ITEM |= {
    "Life Up": "life_up",
    "Sub Tank": "sub_tank",
    "Biometal Upgrade": "weapon_energy_up",
    "Secret Disk": "secret_disk",
}
assert ICON_BY_ITEM.keys() <= ITEMS.keys() and set(ICON_BY_ITEM.values()) <= ICON_CODES.keys()


def icon_code(item: str, own: bool, advancement: bool, useful: bool) -> int:
    """Icon of the item placed at a location: its own sprite for one of ours, else the logo of its class."""
    if own and item in ICON_BY_ITEM:
        return ICON_CODES[ICON_BY_ITEM[item]]
    if advancement:
        return ICON_CODES["logo_progression"]
    if useful:
        return ICON_CODES["logo_useful"]
    return ICON_CODES["logo_filler"]


def build_table(codes: dict[str, int]) -> bytes:
    """The index and the entries of the locations in `codes` (name to icon code).

    A pickup whose location is not in the seed (a refill category left off) gets no
    entry and stays vanilla.
    """
    entries = []
    for name, code in codes.items():
        location = LOCATIONS[name]
        level, idx = ROOMS[location.room].level, location.index
        if not (0 <= level < INDEX_LEVELS and 0 <= idx < 256 and 0 < code < 256):
            raise ValueError("MMZXA: pickup table entry out of range for %r" % name)
        flags = ENTRY_RESPAWNS if name in PICKUPS else 0
        entries.append((level, idx, PICKUP_SLOTS[name], code, flags))
    entries.sort()
    if len(entries) > MAX_ENTRIES:
        raise ValueError(
            "MMZXA: the pickup table does not fit before the next overlay group (%d entries)" % len(entries)
        )
    starts = [sum(1 for e in entries if e[0] < level) for level in range(INDEX_LEVELS + 1)]
    out = bytearray(ENTRIES_OFF - INDEX_OFF)
    struct.pack_into("<%dH" % (INDEX_LEVELS + 1), out, 0, *starts)
    for _level, idx, slot, code, flags in entries:
        out += struct.pack("<BBH", idx, code, slot | flags << ENTRY_SLOT_BITS)
    return bytes(out)


def table_entries(table: bytes) -> dict[str, tuple[int, int, int]]:
    """Name to (slot, code, flags) of every entry of a built table; the reverse of build_table."""
    by_place = {(ROOMS[v.room].level, v.index): n for n, v in LOCATIONS.items() if v.index is not None}
    starts = struct.unpack_from("<%dH" % (INDEX_LEVELS + 1), table, 0)
    body = table[ENTRIES_OFF - INDEX_OFF :]
    out = {}
    for level in range(INDEX_LEVELS):
        for k in range(starts[level], starts[level + 1]):
            idx, code, word = struct.unpack_from("<BBH", body, k * ENTRY_LEN)
            out[by_place[(level, idx)]] = (word & ((1 << ENTRY_SLOT_BITS) - 1), code, word >> ENTRY_SLOT_BITS)
    return out


def build_section(table: bytes) -> bytes:
    """The autoload section: the routines, the switch and the two bitmaps zeroed, then the table."""
    assert len(PICKUP_TABLE_CODE) <= CODE_MAX
    section = PICKUP_TABLE_CODE + bytes(INDEX_OFF - len(PICKUP_TABLE_CODE)) + table
    return section + bytes((-len(section)) % 4)


def patch_pickup_table(arm9, table: bytes) -> None:
    """Bake the seed's pickup table as an autoload section in the free RAM the game never touches."""
    section = build_section(table)
    assert PICKUP_TABLE_ADDR % 4 == 0
    assert PICKUP_TABLE_ADDR + len(section) <= PICKUP_TABLE_END
    arm9.add_section(PICKUP_TABLE_ADDR, section)
