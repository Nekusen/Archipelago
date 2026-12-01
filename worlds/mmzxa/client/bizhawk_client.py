from __future__ import annotations

import collections
import logging
from collections.abc import Awaitable
from typing import TYPE_CHECKING, Any

import worlds._bizhawk as bizhawk
from typing_extensions import override
from worlds._bizhawk.client import BizHawkClient

from .. import rom
from ..constants import GAME_NAME
from ..data.addresses import (
    LIVE_BLOCK,
    NOTIFY_LEVELS,
    NOTIFY_STYLES,
    PLAYER_SNAPSHOT,
    ROM_AP_MAGIC,
    ROM_AP_MAGIC_OFF,
    ROM_AP_VERSION_OFF,
    ROM_GAME_CODE,
    ROM_GAME_CODE_OFF,
    ROM_SLOT_NAME_LEN,
    ROM_SLOT_NAME_OFF,
    STARTUP_TICKS,
)
from ..data.forms import HUMAN_FORM_ID
from ..data.items import AREA_ACCESS_ITEMS, WARP_POINT_ITEMS
from ..data.rooms import ROOMS
from . import checks, deathlink, goal_line, items, missions, notices, pickups, tracker, warps
from .layouts import SaveBlock, Snapshot
from .structs import load
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext


def register_client() -> None:
    """This is just a placeholder function to remind new (and old) world devs to import the client file"""
    pass


class MMZXAClient(BizHawkClient):
    game = GAME_NAME
    system = "NDS"
    patch_suffix = ".apmmzxa"

    logger: logging.Logger
    slot_name: str | None
    notify_cfg: dict[str, int]
    notify_style: str
    notify_queue: collections.deque
    scout_requested: set[int]
    notified_items: int | None
    stage_failed: set[str]

    setup_done: bool
    ingame_ticks: int
    pos_last: tuple[int, int, int, float] | None

    death_link_enabled: bool
    warpsanity: bool
    required_disks: int
    human_item: str | None

    prev_lives: int | None
    prev_deaths: int | None
    prev_death_link: float | None
    death_induced: bool
    pending_death: bool
    death_ticks: int

    items_synced: bool
    pending_sent: set[int]
    pending_sent_at: float | int

    locations_notified: set[int]

    goal_line_written: bytes | None

    transport_nodes: dict[int, str]

    last_valid_form: int

    def __init__(self) -> None:
        super().__init__()
        self.logger = logging.getLogger("Client")
        self.slot_name = None
        # self.pending_where = False  # /mmzxa_where asked for the position
        self.icons_enabled = True  # /mmzxa_icons: pickups drawn as the item they hold
        self.notify_cfg = {"received": 2, "sent": 2}
        # self.notify_user_set = False
        self.notify_style = "full"
        # self.notify_style_user = False
        self.stage_failed = set()
        self._initialize_client()

    @override
    async def game_watcher(self, ctx: BizHawkClientContext) -> None:
        if ctx.server is None or ctx.server.socket.closed or ctx.slot_data is None:
            return
        if not self.setup_done:
            await self._setup(ctx, ctx.slot_data)
        try:
            tick_view = await TickView.read(ctx)
            if self.death_link_enabled:
                await self._run_isolated("deathlink send", deathlink.detect_death(self, ctx, tick_view))
            if not self._in_play(tick_view):
                return
            # if self.pending_where:
            #    self.pending_where = False
            #    log_where(tick)
            await self._run_isolated("position", tracker.send_position(self, ctx, tick_view))
            # what the stages that only look are shown: the ones that write load their own copies
            block, snapshot = await load(ctx, (SaveBlock, LIVE_BLOCK), (Snapshot, PLAYER_SNAPSHOT))
            await self._run_isolated("pickup state", pickups.sync_pickup_state(self, ctx))
            await self._run_isolated("checks", checks.sync_locations(self, ctx, block, snapshot))
            if self.warpsanity:
                await self._run_isolated("warps bought", warps.sync_warp_points(ctx, tick_view))
            await self._run_isolated("missions", missions.sync_mission_state(self, ctx, tick_view))
            # everything that follows from the items waits for the connection's list
            if self.items_synced:
                await self._run_isolated("items", items.sync_items(self, ctx, tick_view))
                await self._run_isolated("forms", items.revert_unowned_form(self, ctx, tick_view))
                await self._run_isolated("goal line", goal_line.sync_goal_line(self, ctx, tick_view))
                await self._run_isolated("notifications", notices.push_notices(self, ctx))
            await self._run_isolated("goal", checks.report_goal(ctx, block))
            if self.death_link_enabled:
                await self._run_isolated("deathlink receive", deathlink.receive_death_link(self, ctx, tick_view))
        except bizhawk.RequestFailedError:
            pass

    async def _setup(self, ctx: BizHawkClientContext, slot_data: dict[str, Any]) -> None:
        """Read the slot options from the slot data, once per validated ROM."""
        self.setup_done = True
        self.death_link_enabled = bool(slot_data.get("death_link", False))
        self.warpsanity = bool(slot_data.get("warpsanity", False))
        self.transport_nodes = self._transport_nodes(self.warpsanity)
        self.required_disks = int(slot_data.get("goal_requirements", {}).get("secret_disks", 0))
        self.human_item = slot_data.get("human_item") or None
        if self.death_link_enabled:
            await ctx.update_death_link(True)
        notify_sent_level = str(slot_data.get("notify_sent", "")).lower()
        if notify_sent_level in NOTIFY_LEVELS:
            self.notify_cfg["sent"] = NOTIFY_LEVELS.index(notify_sent_level)
        notify_received_level = str(slot_data.get("notify_received", "")).lower()
        if notify_received_level in NOTIFY_LEVELS:
            self.notify_cfg["received"] = NOTIFY_LEVELS.index(notify_received_level)
        style = str(slot_data.get("notify_style", "")).lower()
        if style in NOTIFY_STYLES:
            self.notify_style = style

        # for name, fn in COMMANDS.items():
        #    ctx.command_processor.commands[name] = fn

    async def _run_isolated(self, name: str, coroutine: Awaitable[None]) -> None:
        """Run the coroutine isolated from the others, and log if it fails. Skips it for the next iterations."""
        try:
            await coroutine
            self.stage_failed.discard(name)
        except bizhawk.RequestFailedError:
            raise
        except Exception:
            if name not in self.stage_failed:
                self.stage_failed.add(name)
                self.logger.exception("[mmzxa] stage '%s' failed", name)

    def _in_play(self, tick_view: TickView) -> bool:
        """Only considered in play after STARTUP_TICKS happen.
        This is because some structures are still being filled right after a load."""
        if not tick_view.in_game:
            self.ingame_ticks = 0
            return False
        self.ingame_ticks += 1
        return self.ingame_ticks >= STARTUP_TICKS

    def _transport_nodes(self, warpsanity: bool) -> dict[int, str]:
        warp_items = WARP_POINT_ITEMS if warpsanity else AREA_ACCESS_ITEMS
        return {ROOMS[item.room].level: name for name, item in warp_items.items()}

    @override
    async def validate_rom(self, ctx: BizHawkClientContext) -> bool:
        from .. import MMZXAWorld

        try:
            reads = await bizhawk.read(
                ctx.bizhawk_ctx,
                [
                    (ROM_GAME_CODE_OFF, len(ROM_GAME_CODE), "ROM"),
                    (ROM_AP_MAGIC_OFF, len(ROM_AP_MAGIC), "ROM"),
                    (ROM_AP_VERSION_OFF, 4, "ROM"),
                    (ROM_SLOT_NAME_OFF, ROM_SLOT_NAME_LEN, "ROM"),
                ],
            )
        except bizhawk.RequestFailedError:
            return False
        if reads[0] != ROM_GAME_CODE:
            return False
        if reads[1] != ROM_AP_MAGIC:
            self.logger.info(
                "ERROR: this Mega Man ZX Advent ROM is not patched for Archipelago. Generate "
                "the .apmmzxa patch and open it with the launcher to create the patched ROM."
            )
            return False
        rom_version = int.from_bytes(reads[2], "little")
        if rom_version != rom.pack_version(MMZXAWorld.world_version):
            return False
        raw = reads[3]
        end = raw.find(b"\x00")
        try:
            self.slot_name = raw[: end if end >= 0 else ROM_SLOT_NAME_LEN].decode("utf-8")
        except UnicodeDecodeError:
            self.slot_name = None
        ctx.game = self.game

        ctx.items_handling = 0b111
        ctx.want_slot_data = True
        ctx.watcher_timeout = 0.125
        self._initialize_client()
        return True

    def _initialize_client(self) -> None:
        self.setup_done = False
        self.ingame_ticks = 0
        self.pos_last = None
        # slot options, until _setup reads them
        self.death_link_enabled = False
        self.warpsanity = False
        self.required_disks = 0
        self.human_item = None
        self.pending_sent = set()
        self.pending_sent_at = 0.0
        self.locations_notified = set()
        self.notify_queue = collections.deque()
        self.notified_items = None
        self.scout_requested = set()
        # self.connected_at = 0.0
        self.items_synced = False
        self.transport_nodes = {}
        self.goal_line_written = None
        self.last_valid_form = HUMAN_FORM_ID
        # DeathLink
        self.prev_lives = None
        self.prev_deaths = None
        self.prev_death_link = None
        self.pending_death = False
        self.death_ticks = 0
        self.death_induced = False

    @override
    async def set_auth(self, ctx: BizHawkClientContext) -> None:
        if self.slot_name:
            ctx.auth = self.slot_name

    @override
    def on_package(self, ctx: BizHawkClientContext, cmd: str, args: dict) -> None:
        if cmd == "Connected":
            pass
            self.pending_sent = set()
            # self.connected_at = monotonic()
            self.items_synced = False
        elif cmd == "ReceivedItems":
            self.items_synced = True
