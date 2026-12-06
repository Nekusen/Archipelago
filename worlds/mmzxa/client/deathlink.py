"""DeathLink: a death is a trip back to the checkpoint, whoever caused it."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from ..data.addresses import DEATH_ANIMATION_TICKS, PLAYER_DEATH_STATE, STATE_DEATH
from .layouts import PlayerEntity, Session
from .structs import commit, load
from .tickview import TickView

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

    from .bizhawk_client import MMZXAClient

logger = logging.getLogger("Client")


async def detect_death(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    """Detects if the player died, and sends a deathlink if they did, unless the client caused it."""
    lives = tick_view.lives if tick_view.lives_settled else None
    life_lost = client.prev_lives is not None and lives is not None and lives < client.prev_lives
    game_over = client.prev_lives is not None and tick_view.game_over
    counted = client.prev_deaths is not None and tick_view.deaths > client.prev_deaths and tick_view.loaded
    client.prev_deaths = tick_view.deaths
    if life_lost or game_over or counted:
        if client.death_induced:
            client.death_induced = False
        else:
            slot = ctx.slot
            if slot is None:
                return
            await ctx.send_death(f"{ctx.player_names[slot]} ran out of energy.")
        client.prev_death_link = ctx.last_death_link
    client.prev_lives = lives


async def receive_death_link(client: MMZXAClient, ctx: BizHawkClientContext, tick_view: TickView) -> None:
    """Checks if there's any death link to receive for the player,
    and applies a death once the player has control if they do"""
    if client.prev_death_link is None:
        client.prev_death_link = ctx.last_death_link
    if ctx.last_death_link > client.prev_death_link:
        client.prev_death_link = ctx.last_death_link
        client.pending_death = True
    if not client.pending_death or tick_view.script_running:
        return
    if client.death_ticks == 0:
        (player,) = await load(ctx, *PlayerEntity.requests())
        player.hp = 0
        player.state = PLAYER_DEATH_STATE
        if await commit(ctx, [tick_view.guard], player):
            client.death_ticks = 1
        return
    client.death_ticks += 1
    if client.death_ticks < DEATH_ANIMATION_TICKS:
        return
    (session,) = await load(ctx, *Session.requests())
    session.state = STATE_DEATH
    session.companions = bytes(Session.companions.size)
    if await commit(ctx, [tick_view.guard], session):
        client.pending_death = False
        client.death_ticks = 0
        client.death_induced = True
        logger.info("[mmzxa] DeathLink received: death applied")
