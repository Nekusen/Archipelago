from __future__ import annotations

from typing import TYPE_CHECKING

import worlds._bizhawk as bizhawk

from ..data.addresses import DOM
from ..data.locations import LOCATIONS, PICKUPS
from ..rom.table import BITMAP_LEN, CHECKED_OFF, COLLECTED_OFF, FLAGS_OFF, PICKUP_SLOTS, PICKUP_TABLE_ADDR

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient

SLOT_LOCATIONS = {slot: LOCATIONS[n].id for n, slot in PICKUP_SLOTS.items()}
LOCATION_SLOTS = {loc: slot for slot, loc in SLOT_LOCATIONS.items()}
REFILL_SLOTS = frozenset(slot for n, slot in PICKUP_SLOTS.items() if n in PICKUPS)


PICKUP_STATE_ADDR = PICKUP_TABLE_ADDR + FLAGS_OFF
PICKUP_STATE_LEN = CHECKED_OFF - FLAGS_OFF + BITMAP_LEN
PICKUP_CHECKED_REL = CHECKED_OFF - FLAGS_OFF
PICKUP_ICONS_OFF = 1
PICKUP_COLLECTED_ADDR = PICKUP_TABLE_ADDR + COLLECTED_OFF


async def sync_pickup_state(client: MMZXAClient, ctx: BizHawkClientContext) -> None:
    want = bytearray(PICKUP_STATE_LEN)
    want[0] = 0 if client.icons_enabled else PICKUP_ICONS_OFF
    for loc in ctx.checked_locations:
        slot = LOCATION_SLOTS.get(loc)
        if slot is not None:
            want[PICKUP_CHECKED_REL + (slot >> 3)] |= 1 << (slot & 7)
    cur = (await bizhawk.read(ctx.bizhawk_ctx, [(PICKUP_STATE_ADDR, PICKUP_STATE_LEN, DOM)]))[0]
    if cur != bytes(want):
        await bizhawk.write(ctx.bizhawk_ctx, [(PICKUP_STATE_ADDR, bytes(want), DOM)])


async def get_collected_pickups(ctx: BizHawkClientContext) -> set[int]:
    raw = (await bizhawk.read(ctx.bizhawk_ctx, [(PICKUP_COLLECTED_ADDR, BITMAP_LEN, DOM)]))[0]
    found = {SLOT_LOCATIONS[slot] for slot in REFILL_SLOTS if raw[slot >> 3] & (1 << (slot & 7))}
    return found & set(ctx.server_locations)
