"""Teleporting, and the warp points bought: the game reloads the level its checkpoint record names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..data.locations import WARPS
from ..data.rooms import HUB, ROOMS
from ..rom.warps import WARP_BOUGHT_FLAG_BASE
from .layouts import SaveBlock
from .structs import commit, load
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

HUB_LEVEL, (HUB_X, HUB_Y) = ROOMS[HUB.room].level, HUB.pos
# location id -> the flag a warp point sets when paid for (the patched game's "bought" flag)
WARP_FLAGS = {warp.id: WARP_BOUGHT_FLAG_BASE + ROOMS[warp.room].level for warp in WARPS.values()}


async def sync_warp_points(ctx: BizHawkClientContext, tick_view: TickView) -> None:
    flags = [WARP_FLAGS[loc] for loc in ctx.checked_locations if loc in WARP_FLAGS]
    if not flags:
        return
    copies = await load(ctx, *SaveBlock.requests())
    for block in copies:
        block.set_flags(flags)
    await commit(ctx, [tick_view.guard], *copies)
