"""Position for Universal Tracker: the level and pixel coordinates its map tab follows."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from ..data.addresses import POS_INTERVAL, POS_KEY, POS_MIN_DELTA
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient


async def send_position(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    """Publish [level, x, y] for Universal Tracker."""
    if not ctx.slot:
        return
    now = time.monotonic()
    last = client.pos_last
    if last is not None and tick_view.level == last[0]:
        if now - last[3] < POS_INTERVAL:
            return
        if abs(tick_view.x - last[1]) < POS_MIN_DELTA and abs(tick_view.y - last[2]) < POS_MIN_DELTA:
            return
    client.pos_last = (tick_view.level, tick_view.x, tick_view.y, now)
    await ctx.send_msgs(
        [
            {
                "cmd": "Set",
                "key": POS_KEY % ctx.slot,
                "default": [0, 0, 0],
                "want_reply": False,
                "operations": [
                    {"operation": "replace", "value": [int(tick_view.level), int(tick_view.x), int(tick_view.y)]}
                ],
            }
        ]
    )
