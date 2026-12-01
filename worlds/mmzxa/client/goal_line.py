from __future__ import annotations

from typing import TYPE_CHECKING

import worlds._bizhawk as bizhawk

from ..data.addresses import DOM
from ..logic.document import DISK_ITEM
from ..rom.ui import GOAL_LINE_ADDR, GOAL_LINE_BUF_LEN, GOAL_LINE_GLYPHS, PAUSE_TEXT_LINE_BREAK
from .items import received_counts
from .text import encode_text
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient


async def sync_goal_line(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    if client.required_disks <= 0:
        return
    data = _goal_line_bytes("", _progress_line(received_counts(ctx)[DISK_ITEM], client.required_disks))
    if data == client.goal_line_written:
        return
    if await bizhawk.guarded_write(ctx.bizhawk_ctx, [(GOAL_LINE_ADDR, data, DOM)], [tick_view.guard]):
        client.goal_line_written = data


def _goal_line_bytes(first: str, second: str) -> bytes:
    def line(text: str) -> bytes:
        enc = encode_text(text)[:GOAL_LINE_GLYPHS]
        return enc + bytes(GOAL_LINE_GLYPHS - len(enc))

    sep = bytes([PAUSE_TEXT_LINE_BREAK]) if first else b"\x00"
    data = line(first) + sep + line(second)
    assert len(data) == GOAL_LINE_BUF_LEN
    return data


def _progress_line(owned: int, required: int) -> str:
    return f"Secret Disks {owned}/{required}"
