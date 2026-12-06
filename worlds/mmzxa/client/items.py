from __future__ import annotations

import collections
from typing import TYPE_CHECKING

from ..data.addresses import (
    BASE_MAX_HP,
    BASE_WEAPON_ENERGY,
    CLIENT_STATE_MAGIC,
    DNA_EMPTY,
    DNA_LIST_LEN,
    FORM_REQUEST_IDLE,
    FREE_ACTIONS,
    HUMAN_FORM_CELL_OFF,
    HUMAN_FORM_CELL_ON,
    LIVE_BLOCK,
    MAX_E_CRYSTALS,
    MAX_HP_PER_LIFE_UP,
    MAX_LIVES,
    MAX_UPGRADES,
    OWNED_TANKS_MASK,
    TRAIN_PARKED_FLAG,
    TRANSPORT_FLAG_BASE,
    VISITED_FLAG_BASE,
    WEAPON_ENERGY_PER_UPGRADE,
)
from ..data.doors import TRAIN_REPAIRED_FLAG
from ..data.forms import ALL_FORMS, HUMAN_FORM_ID
from ..data.items import CHIPS, FILLERS, FORMS, ITEMS, KEYS
from ..data.model import E_CRYSTALS, ENERGY_REFILL, EXTRA_LIFE, MISSION_DONE, WEAPON_REFILL
from ..data.rooms import ROOMS, TRANSPORT_ALWAYS
from ..rom.upgrades import WEAPON_ENERGY_UPS_SHIFT
from .layouts import ClientState, PlayerEntity, SaveBlock, Snapshot, TransformRequest
from .structs import commit, load
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient

ITEM_BY_ID = {item.id: name for name, item in ITEMS.items()}
FORM_BY_DNA = {form.dna: form for form in ALL_FORMS}
HUB_LEVELS = [ROOMS[room].level for room in TRANSPORT_ALWAYS]


async def sync_items(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    await _sync_forms(client, ctx, tick_view)
    await _sync_transport(client, ctx, tick_view)
    await _sync_keys(client, ctx, tick_view)
    await _sync_max_hp(client, ctx, tick_view)
    await _sync_sub_tanks(client, ctx, tick_view)
    await _sync_weapon_energy_ups(client, ctx, tick_view)
    await _sync_chips(client, ctx, tick_view)
    await _grant_consumables(client, ctx, tick_view)


async def _sync_forms(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    if tick_view.script_running or not tick_view.in_game:
        return

    owned = _get_owned_forms(ctx)
    live, checkpoint = await load(ctx, *SaveBlock.requests())
    current = [dna for dna in live.dna_list if dna != DNA_EMPTY]
    wanted = [dna for dna in current if dna in owned] + [dna for dna in owned if dna not in current]
    image = bytes(wanted) + bytes([DNA_EMPTY]) * (DNA_LIST_LEN - len(wanted))
    human_cell = HUMAN_FORM_CELL_ON if _is_human_owned(client, ctx) else HUMAN_FORM_CELL_OFF
    new_list, new_cell = live.dna_list != image, live.human_cell != human_cell
    for block in (live, checkpoint):
        if new_list:
            block.dna_list = image
        if new_cell:
            block.human_cell = human_cell
        for form in ALL_FORMS:
            block.set_flag(form.owned_flag, form.dna in owned)
    await commit(ctx, [tick_view.guard], live, checkpoint)


def received_names(ctx: BizHawkClientContext) -> list[str]:
    return [ITEM_BY_ID[item.item] for item in ctx.items_received if item.item in ITEM_BY_ID]


def received_counts(ctx: BizHawkClientContext) -> collections.Counter:
    return collections.Counter(received_names(ctx))


def _get_owned_forms(ctx: BizHawkClientContext) -> list[int]:
    out: list[int] = []
    for name in received_names(ctx):
        if name in FORMS and FORMS[name].form.dna not in out:
            out.append(FORMS[name].form.dna)
    return out


def _is_human_owned(client: MMZXAClient, ctx: BizHawkClientContext) -> bool:
    return client.human_item is None or client.human_item in received_names(ctx)


async def _sync_transport(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    received = set(received_names(ctx))
    opened, closed = [], []
    for level in HUB_LEVELS:
        opened += [VISITED_FLAG_BASE + level, TRANSPORT_FLAG_BASE + level]
    for level, name in client.transport_nodes.items():
        if name in received:
            opened += [VISITED_FLAG_BASE + level, TRANSPORT_FLAG_BASE + level]
        else:
            closed.append(TRANSPORT_FLAG_BASE + level)
    save = await load(ctx, *SaveBlock.requests())
    for block in save:
        block.set_flags(opened, closed)
    await commit(ctx, [tick_view.guard], *save)


async def _sync_keys(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    received = set(received_names(ctx))
    live, checkpoint = await load(ctx, *SaveBlock.requests())
    owned = {
        name
        for name, key in KEYS.items()
        if name in received and (key.after_mission is None or live.mission(key.after_mission) == MISSION_DONE)
    }
    set_flags = [key.flag for name, key in KEYS.items() if name in owned]
    clear_flags = [key.flag for name, key in KEYS.items() if name not in owned]
    if TRAIN_REPAIRED_FLAG in set_flags:
        clear_flags.append(TRAIN_PARKED_FLAG)
    for block in (live, checkpoint):
        block.set_flags(set_flags, clear_flags)
    await commit(ctx, [tick_view.guard], live, checkpoint)


async def _sync_max_hp(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    snapshots = await load(ctx, *Snapshot.requests())
    for snapshot in snapshots:
        snapshot.max_hp = BASE_MAX_HP + MAX_HP_PER_LIFE_UP * min(MAX_UPGRADES, received_counts(ctx)["Life Up"])
    await commit(ctx, [tick_view.guard], *snapshots)


async def _sync_sub_tanks(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    wanted = _first_bits(received_counts(ctx)["Sub Tank"])
    copies = await load(ctx, *Snapshot.requests())
    for snapshot in copies:
        snapshot.sub_tanks = snapshot.sub_tanks & ~OWNED_TANKS_MASK & 0xFF | wanted
    await commit(ctx, [tick_view.guard], *copies)


def _first_bits(count: int) -> int:
    return (1 << min(MAX_UPGRADES, count)) - 1


async def _sync_weapon_energy_ups(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    wanted = _first_bits(received_counts(ctx)["Biometal Upgrade"]) << WEAPON_ENERGY_UPS_SHIFT
    copies = await load(ctx, *ClientState.requests())
    for state in copies:
        state.biometal_ups = wanted
    await commit(ctx, [tick_view.guard], *copies)


async def _sync_chips(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    received = set(received_names(ctx))
    live, checkpoint = await load(ctx, *SaveBlock.requests())
    owned = {name for name, key in CHIPS.items() if name in received}
    set_flags = [key.flag for name, key in CHIPS.items() if name in owned]
    clear_flags = [key.flag for name, key in CHIPS.items() if name not in owned]
    for block in (live, checkpoint):
        block.set_flags(set_flags, clear_flags)
    await commit(ctx, [tick_view.guard], live, checkpoint)


async def _grant_consumables(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    consumables = [FILLERS[name] for name in received_names(ctx) if name in FILLERS]
    state, state_checkpoint, live, checkpoint, player = await load(
        ctx, *ClientState.requests(), *Snapshot.requests(), *PlayerEntity.requests()
    )
    signed = state.magic == CLIENT_STATE_MAGIC
    applied = state.applied if signed else 0
    if signed and applied >= len(consumables):
        return

    for copy in (state, state_checkpoint):
        copy.magic = CLIENT_STATE_MAGIC
        copy.applied = max(applied, len(consumables))

    effects = [item.effect for item in consumables[applied:]]
    crystals_gain = sum(item.amount for item in consumables[applied:] if item.effect == E_CRYSTALS)
    lives_gain = effects.count(EXTRA_LIFE)

    for snapshot in (live, checkpoint):
        snapshot.e_crystals = min(MAX_E_CRYSTALS, snapshot.e_crystals + crystals_gain)
        snapshot.lives = min(MAX_LIVES, snapshot.lives + lives_gain)
        if WEAPON_REFILL in effects:
            snapshot.weapon_energy = BASE_WEAPON_ENERGY + WEAPON_ENERGY_PER_UPGRADE * min(
                MAX_UPGRADES, received_counts(ctx)["Biometal Upgrade"]
            )

    if ENERGY_REFILL in effects and player.hp:
        player.hp = BASE_MAX_HP + MAX_HP_PER_LIFE_UP * min(MAX_UPGRADES, received_counts(ctx)["Life Up"])

    await commit(ctx, [tick_view.guard], state, state_checkpoint, live, checkpoint, player)


async def revert_unowned_form(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    if tick_view.script_running:
        return
    block, player, request = await load(
        ctx, (SaveBlock, LIVE_BLOCK), *PlayerEntity.requests(), *TransformRequest.requests()
    )
    valid_forms = {FORM_BY_DNA[d].form_id for d in _get_owned_forms(ctx)}
    if _is_human_owned(client, ctx):
        valid_forms.add(HUMAN_FORM_ID)
    if block.form in valid_forms or not valid_forms:
        client.last_valid_form = block.form
        return
    if player.action not in FREE_ACTIONS or player.forced_transform or request.form != FORM_REQUEST_IDLE:
        return
    request.form = client.last_valid_form if client.last_valid_form in valid_forms else sorted(valid_forms)[0]
    await commit(ctx, [tick_view.guard], request)
