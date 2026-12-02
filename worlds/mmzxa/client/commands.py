"""Console commands for the player (registered by the client on connect)."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from ..constants import GAME_NAME
from ..data.addresses import NOTIFY_LEVELS, NOTIFY_STYLES
from ..data.rooms import ROOMS

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientCommandProcessor

    from .bizhawk_client import MMZXAClient

logger = logging.getLogger("Client")

ROOM_BY_LEVEL = {room.level: room.label for room in ROOMS.values()}


def _cmd_notify(self: BizHawkClientCommandProcessor, *args: str) -> None:
    """Notice levels: /mmzxa_notify [received|sent] <off|progression|useful|all> | <short|full>."""
    handler = _handler(self)
    if handler is None:
        return
    words = [str(a).lower() for a in args]
    if len(words) == 1 and words[0] in NOTIFY_LEVELS:
        handler.notify_cfg["received"] = handler.notify_cfg["sent"] = NOTIFY_LEVELS.index(words[0])
    elif len(words) == 1 and words[0] in NOTIFY_STYLES:
        handler.notify_style = words[0]
    elif len(words) == 2 and words[0] in ("received", "sent") and words[1] in NOTIFY_LEVELS:
        handler.notify_cfg[words[0]] = NOTIFY_LEVELS.index(words[1])
    elif words:
        logger.error(
            "usage: /mmzxa_notify <off|progression|useful|all>  or  "
            "/mmzxa_notify [received|sent] <off|progression|useful|all>  or  "
            "/mmzxa_notify <short|full>"
        )
        return
    logger.info(
        f"mmzxa_notify: received={NOTIFY_LEVELS[handler.notify_cfg['received']]}, "
        f"sent={NOTIFY_LEVELS[handler.notify_cfg['sent']]}, style={handler.notify_style}"
    )


def _cmd_goal(self: BizHawkClientCommandProcessor, *args: str) -> None:
    """Report the goal requirement and how far along it is."""
    from ..logic.document import DISK_ITEM
    from .items import received_counts

    handler = _handler(self)
    if handler is None:
        return
    if handler.required_disks <= 0:
        logger.info("mmzxa_goal: no Secret Disk requirement.")
        return
    goal = self.ctx.slot_data.get("goal_requirements", {}).get("secret_disks") if self.ctx.slot_data else {}
    logger.info(
        f"mmzxa_goal: Secret Disks {received_counts(self.ctx)[DISK_ITEM]} of {handler.required_disks} "
        f"received ({int(goal.get('total_secret_disks', handler.required_disks))} in the multiworld)."
    )


def _handler(processor: BizHawkClientCommandProcessor) -> MMZXAClient | None:
    """Our client behind the console, or None when another game is connected."""
    handler = processor.ctx.client_handler
    return handler if getattr(handler, "game", None) == GAME_NAME else None


COMMANDS = {
    "mmzxa_goal": _cmd_goal,
    "mmzxa_notify": _cmd_notify,
}
