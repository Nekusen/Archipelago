"""On-screen notices: the "Got" and "Sent" lines the game shows in its small popup.

Scout requests live here too: the "Sent" notices need to know what each location holds.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import worlds._bizhawk as bizhawk
from NetUtils import NetworkItem

from ..data.addresses import DOM, NOTIFY_DUR, NOTIFY_END, NOTIFY_GREEN, NOTIFY_PAGE, NOTIFY_QUEUE_MAX, NOTIFY_WHITE
from ..data.items import ITEMS
from ..data.model import PROGRESSION, USEFUL
from ..logic.document import DISK_ITEM
from ..rom.ui import NOTIFY_ADDR, NOTIFY_BUF_MAX, NOTIFY_BUF_OFF, NOTIFY_DUR_OFF, NOTIFY_POPUP_GLYPHS, NOTIFY_REQUEST
from . import text
from .text import SPACE

DISK_ITEM_ID = ITEMS[DISK_ITEM].id
GOAL_OPEN_NOTICE = ("[AP] Goal: ", "Ouroboros trip open", "")
LEVEL_PROGRESSION, LEVEL_USEFUL, LEVEL_REST = 1, 2, 3
OWN_ITEM_LEVELS = {
    item.id: {PROGRESSION: LEVEL_PROGRESSION, USEFUL: LEVEL_USEFUL}.get(item.classification, LEVEL_REST)
    for item in ITEMS.values()
}

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient


async def push_notices(client: MMZXAClient, ctx: BizHawkClientContext) -> None:
    """Queue the notices of the new items and hand one to the game when its popup is free."""
    msgs = _scout_requests(client, ctx)
    if msgs:
        await ctx.send_msgs(msgs)
    queue_received_notices(client, ctx)
    if not client.notify_queue:
        return
    pending = (await bizhawk.read(ctx.bizhawk_ctx, [(NOTIFY_ADDR, 1, DOM)]))[0][0]
    if pending:
        return
    data = client.notify_queue.popleft()
    await bizhawk.write(
        ctx.bizhawk_ctx,
        [
            (NOTIFY_ADDR + NOTIFY_BUF_OFF, data, DOM),
            (NOTIFY_ADDR + NOTIFY_DUR_OFF, NOTIFY_DUR.to_bytes(2, "little"), DOM),
            (NOTIFY_ADDR, bytes([NOTIFY_REQUEST]), DOM),
        ],
    )


def queue_sent_notices(client: MMZXAClient, ctx: BizHawkClientContext, newly: set) -> None:
    """Queue "Sent <item> to <player>" for new checks holding another player's item."""
    lvl = client.notify_cfg["sent"]
    if lvl == 0:
        return
    infos = ctx.locations_info or {}
    for loc in sorted(newly):
        info = infos.get(loc)
        if info is None or info.player == ctx.slot or _item_level(info.flags) > lvl:
            continue
        if len(client.notify_queue) >= NOTIFY_QUEUE_MAX:
            break
        try:
            item = ctx.item_names.lookup_in_slot(info.item, info.player)
        except Exception:
            item = str(info.item)
        who = ctx.player_names.get(info.player, str(info.player))
        client.notify_queue.append(_notify_bytes("[AP] Sent ", item, " to " + who, client.notify_style))


def queue_received_notices(client: MMZXAClient, ctx: BizHawkClientContext) -> None:
    """Queue "Got <item>" for the items that arrived since the last tick."""
    n = len(ctx.items_received)
    if client.notified_items is None:
        client.notified_items = n
    notif_lvl = client.notify_cfg["received"]
    while client.notified_items < n:
        item = ctx.items_received[client.notified_items]
        client.notified_items += 1
        tail = ""
        goal_open = False
        if item.item == DISK_ITEM_ID and client.required_disks > 0:
            got = sum(1 for it in ctx.items_received[: client.notified_items] if it.item == DISK_ITEM_ID)
            tail = f" ({got}/{client.required_disks})"
            goal_open = got == client.required_disks
        if notif_lvl != 0 and _received_level(item) <= notif_lvl and len(client.notify_queue) < NOTIFY_QUEUE_MAX:
            try:
                item_name = ctx.item_names.lookup_in_game(item.item)
            except Exception:
                item_name = str(item.item)
            if item.player != ctx.slot:
                tail += " from " + ctx.player_names.get(item.player, str(item.player))
            client.notify_queue.append(_notify_bytes("[AP] Got ", item_name, tail, client.notify_style))
        if goal_open:
            client.notify_queue.append(_notify_bytes(*GOAL_OPEN_NOTICE, client.notify_style))


def _scout_requests(client: MMZXAClient, ctx: BizHawkClientContext) -> list:
    if client.notify_cfg["sent"] == 0:
        return []
    info = ctx.locations_info or {}
    if not info and client.scout_requested:
        client.scout_requested = set()
    pending = set(ctx.missing_locations) - set(info) - client.scout_requested
    if not pending:
        return []
    client.scout_requested |= pending
    return [{"cmd": "LocationScouts", "locations": sorted(pending), "create_as_hint": 0}]


def _received_level(item: NetworkItem) -> int:
    if item.flags:
        return _item_level(item.flags)
    return OWN_ITEM_LEVELS.get(item.item, LEVEL_REST)


def _item_level(flags: int) -> int:
    """Level of an item for the notice threshold, from the class flags the server sends."""
    if flags & 0b001:
        return LEVEL_PROGRESSION
    if flags & 0b010:
        return LEVEL_USEFUL
    return LEVEL_REST


def _notify_bytes(head: str, item: str, tail: str, style: str = "short") -> bytes:
    n = NOTIFY_POPUP_GLYPHS
    if style == "full":
        pages = _notify_pages(head, item, tail, n)
        while len(pages) > 1 and sum(len(p) + 1 for p in pages) > NOTIFY_BUF_MAX:
            pages.pop()
        return NOTIFY_PAGE.join(pages) + NOTIFY_END
    if len(head) + len(item) + len(tail) > n:
        tail = ""
    if len(head) + len(item) > n:
        item = item[: max(0, n - len(head) - 1)] + "."
    return (
        text.encode_text(head)
        + NOTIFY_GREEN
        + text.encode_text(item)
        + NOTIFY_WHITE
        + text.encode_text(tail)
        + NOTIFY_END
    )


def _notify_pages(head: str, item: str, tail: str, n: int = NOTIFY_POPUP_GLYPHS) -> list[bytes]:
    # keep " from X" together so no page ends with a dangling "from"
    tail_words = [tail.strip()] if 0 < len(tail.strip()) <= n else tail.split()
    words = [(w, False) for w in head.split()] + [(w, True) for w in item.split()] + [(w, False) for w in tail_words]
    pages: list[list[tuple[str, bool]]] = []
    line: list[tuple[str, bool]] = []
    used = 0
    for w, green in words:
        while len(w) > n:
            if line:
                pages.append(line)
                line, used = [], 0
            pages.append([(w[:n], green)])
            w = w[n:]  # noqa: PLW2901  the word is consumed one page-sized chunk at a time
        need = len(w) + (1 if line else 0)
        if used + need > n:
            pages.append(line)
            line, used = [], 0
            need = len(w)
        line.append((w, green))
        used += need
    if line:
        pages.append(line)
    out = []
    for pg in pages:
        buf = bytearray()
        color = None
        for j, (w, green) in enumerate(pg):
            if j:
                buf.append(SPACE)
            if green != color:
                buf += NOTIFY_GREEN if green else NOTIFY_WHITE
                color = green
            buf += text.encode_text(w)
        out.append(bytes(buf))
    return out
