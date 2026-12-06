from __future__ import annotations

from time import monotonic
from typing import TYPE_CHECKING

from NetUtils import ClientStatus

from ..data.addresses import RESEND_SECONDS, WEAPON_ENERGY_UP_FLAG_BASE
from ..data.bosses import ALBERT
from ..data.locations import BOSSES, DISKS, MISSIONS, UPGRADES
from ..data.model import LIFE_UP, SUB_TANK, WEAPON_ENERGY_UP
from ..rom.upgrades import SUB_TANK_COLLECTED_SHIFT
from . import notices, pickups
from .layouts import ClientState, SaveBlock, Snapshot
from .structs import Field
from .warps import WARP_FLAGS

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient

# Location id -> the flag that shows it as done
FLAG_CHECKS: dict[int, int] = {disk.id: disk.flag for disk in DISKS.values()}
FLAG_CHECKS |= {location.id: location.boss.defeated_flag for location in BOSSES.values()}
FLAG_CHECKS |= WARP_FLAGS
FLAG_CHECKS |= {
    location.id: WEAPON_ENERGY_UP_FLAG_BASE + location.slot
    for location in UPGRADES.values()
    if location.category == WEAPON_ENERGY_UP  # Biometal Upgrades are on save block, flags 554-557
}
# Location id -> (field of the player's snapshot, bit). LifeUps and SubTanks are stored in player's snapshot
SNAPSHOT_CHECKS: dict[int, tuple[Field, int]] = {
    location.id: (Snapshot.life_ups, location.slot)
    if location.category == LIFE_UP
    else (Snapshot.sub_tanks, location.slot + SUB_TANK_COLLECTED_SHIFT)
    for location in UPGRADES.values()
    if location.category in (LIFE_UP, SUB_TANK)
}
# Location id -> (mission, the value its byte holds once done)
MISSION_CHECKS: dict[int, tuple[int, int]] = {
    location.id: (location.mission, location.done_at) for location in MISSIONS.values()
}


async def sync_locations(
    client: MMZXAClient, ctx: BizHawkClientContext, block: SaveBlock, snapshot: Snapshot, client_state: ClientState
) -> None:
    found = _get_game_cleared_locations(block, snapshot, client_state) & set(ctx.server_locations)
    found |= await pickups.get_collected_pickups(ctx)
    missing = found - set(ctx.checked_locations)
    if not missing:
        client.pending_sent = set()
        return
    now = monotonic()
    if missing != client.pending_sent or now - client.pending_sent_at >= RESEND_SECONDS:
        client.pending_sent, client.pending_sent_at = missing, now
        await ctx.check_locations(found)
        new = missing - client.locations_notified
        if new:
            notices.queue_sent_notices(client, ctx, new)
            client.locations_notified |= new


def _get_game_cleared_locations(block: SaveBlock, snapshot: Snapshot, client_state: ClientState) -> set[int]:
    """Ids of the locations the save block and the player's snapshot show as done."""
    # Save Block flags -> Disks + Bosses defeated + Warps + Biometal Upgrades
    found = {location for location, flag in FLAG_CHECKS.items() if block.flag(flag)}
    # Snapshot flags -> LifeUps + Subtanks
    found |= {location for location, (field, bit) in SNAPSHOT_CHECKS.items() if snapshot.get(field) & (1 << bit)}
    # Mission cleared flags
    found |= {
        location
        for location, (mission, value) in MISSION_CHECKS.items()
        if block.mission(mission) == value or client_state.is_mission_closed(mission)
    }
    return found


async def report_goal(ctx: BizHawkClientContext, block: SaveBlock) -> None:
    if not ctx.finished_game and block.flag(ALBERT.defeated_flag):
        ctx.finished_game = True
        await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
