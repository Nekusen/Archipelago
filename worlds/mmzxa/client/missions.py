from __future__ import annotations

from typing import TYPE_CHECKING

from ..data.addresses import (
    OUROBOROS_TRIP_PENDING,
    OUROBOROS_TRIP_TAKEN,
    TOWER_SCENE_SEEN,
    TOWER_SHUTTER_FLAG,
    TRAIN_BUCKFIRE_DEFEATED,
    TRAIN_LESSON_FLAGS,
)
from ..data.bosses import ALBERT
from ..data.locations import MISSIONS
from ..data.missions import Mission
from ..data.model import MISSION_DONE, MISSION_OFFERED, MissionLocation
from ..data.rooms import HUB, ROOMS, rooms_of
from ..logic.document import DISK_ITEM
from ..rom.story import OUROBOROS_SCENE_VALUE
from .items import received_counts
from .layouts import ClientState, SaveBlock
from .structs import commit, load
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient

OUROBOROS_LEVELS = {ROOMS[room].level for room in rooms_of("q")}
TOWER_LEVELS = {ROOMS[room].level for room in rooms_of("f")}
HUB_LEVEL = ROOMS[HUB.room].level
TOWER = next(entry for entry in MISSIONS.values() if entry.mission == Mission.CRASH_SITE_TOWER)


async def sync_mission_state(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    live, checkpoint, live_client_state, _checkpoint_client_state = await load(
        ctx, *SaveBlock.requests(), *ClientState.requests()
    )
    _close_completed_missions(live, live_client_state)
    wanted_mission_states = _get_enforced_missions_state(client, ctx, tick_view, live, live_client_state)
    flags_to_set, flags_to_clear = _get_flag_enforcement_fixes(
        live, tick_view, live_client_state, wanted_mission_states
    )

    for block in (live, checkpoint):
        for mission, value in wanted_mission_states.items():
            block.set_mission(mission, value)
        block.set_flags(flags_to_set, flags_to_clear)
    await commit(ctx, [tick_view.guard], live, checkpoint, live_client_state)


def _close_completed_missions(live: SaveBlock, live_client_state: ClientState) -> None:
    for entry in MISSIONS.values():
        current = live.mission(entry.mission)
        if current == entry.done_at or (current == MISSION_DONE and _bosses_down(entry, live)):
            live_client_state.close_mission(entry.mission)


def _get_enforced_missions_state(
    client: MMZXAClient,
    ctx: BizHawkClientContext,
    tick_view: TickView,
    live: SaveBlock,
    live_client_state: ClientState,
) -> dict[Mission, int]:
    wanted_mission_states: dict[Mission, int] = {}
    for entry in MISSIONS.values():
        current = live.mission(entry.mission)
        if entry.mission == Mission.TO_ALBERTS_HIDEOUT:
            value = _ouroboros_trip_wanted_scene_byte(
                entry,
                current,
                live_client_state,
                live,
                (
                    live.mission(Mission.TO_THE_OUROBOROS) == 0
                    and tick_view.level == HUB_LEVEL
                    and _goal_met(client, ctx)
                ),
            )
        else:
            value = _wanted_mission_byte(entry, current, live_client_state, live)
        if value != current:
            wanted_mission_states[entry.mission] = value
    if live.mission(Mission.TO_THE_OUROBOROS) == OUROBOROS_TRIP_PENDING and (
        tick_view.level in OUROBOROS_LEVELS or live.flag(ALBERT.defeated_flag)
    ):
        wanted_mission_states[Mission.TO_THE_OUROBOROS] = OUROBOROS_TRIP_TAKEN
    return wanted_mission_states


def _wanted_mission_byte(entry: MissionLocation, current: int, live_client_state: ClientState, block: SaveBlock) -> int:
    is_closed = live_client_state.is_mission_closed(entry.mission)
    if is_closed:
        return MISSION_DONE
    if _bosses_down(entry, block) and current < entry.after_bosses:
        return entry.after_bosses
    if entry.offer and current == 0:
        return MISSION_OFFERED
    return current


def _ouroboros_trip_wanted_scene_byte(
    entry: MissionLocation, current: int, live_client_state: ClientState, block: SaveBlock, arm: bool
) -> int:
    down = _bosses_down(entry, block)
    is_closed = live_client_state.is_mission_closed(entry.mission)
    if arm and (is_closed or not down):
        return OUROBOROS_SCENE_VALUE
    if not is_closed and current == MISSION_DONE and not down:
        return MISSION_OFFERED
    return _wanted_mission_byte(entry, current, live_client_state, block)


def _bosses_down(entry: MissionLocation, block: SaveBlock) -> bool:
    return all(block.flag(boss.defeated_flag) for boss in entry.bosses)


def _goal_met(client: MMZXAClient, ctx: BizHawkClientContext) -> bool:
    return received_counts(ctx)[DISK_ITEM] >= client.required_disks


def _get_flag_enforcement_fixes(
    live: SaveBlock, tick_view: TickView, client_state: ClientState, wanted_mission_states: dict[Mission, int]
) -> tuple[list[int], list[int]]:
    flags_to_set, flags_to_clear = [], []

    if live.mission(Mission.TRANSPORT_CONTAINER) >= TRAIN_BUCKFIRE_DEFEATED and any(
        live.flag(flag) for flag in TRAIN_LESSON_FLAGS
    ):
        flags_to_clear += TRAIN_LESSON_FLAGS

    if (
        live.mission(TOWER.mission) == TOWER_SCENE_SEEN
        and tick_view.level not in TOWER_LEVELS
        and not client_state.is_mission_closed(TOWER.mission)
        and not _bosses_down(TOWER, live)
    ):
        wanted_mission_states[TOWER.mission] = MISSION_OFFERED
        flags_to_set.append(TOWER_SHUTTER_FLAG)
    # only a rectangle past Rospark's arena reopens the shutter. If the player warps out the lock stays closed
    elif _bosses_down(TOWER, live) and not live.flag(TOWER_SHUTTER_FLAG):
        flags_to_set.append(TOWER_SHUTTER_FLAG)
    return flags_to_set, flags_to_clear
