from __future__ import annotations

from typing import TYPE_CHECKING, Self

from ..data.addresses import PLAYER, PLAYER_SNAPSHOT, SCENE_SCRIPT_RUNNING, STATE_INGAME
from .layouts import DeathCount, PlayerEntity, PlayerPointer, SceneScript, Session, Snapshot
from .structs import Write, load

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext


class TickView:
    """What the watcher read at the start of this tick."""

    def __init__(
        self,
        session: Session,
        player: PlayerEntity,
        snapshot: Snapshot,
        pointer: PlayerPointer,
        scene: SceneScript,
        deaths: DeathCount,
    ) -> None:
        self.session = session
        self.player = player
        self.snapshot = snapshot
        self.loaded: bool = pointer.value == PLAYER
        self.script_running = bool(scene.flags & SCENE_SCRIPT_RUNNING)
        self.deaths: int = deaths.value
        self.guard: Write = session.guard_of(Session.state)

    @classmethod
    async def read(cls, ctx: BizHawkClientContext) -> Self:
        return cls(
            *await load(
                ctx,
                *Session.requests(),
                *PlayerEntity.requests(),
                (Snapshot, PLAYER_SNAPSHOT),
                *PlayerPointer.requests(),
                *SceneScript.requests(),
                *DeathCount.requests(),
            )
        )

    @property
    def in_game(self) -> bool:
        """Game state is valid means state=0x500. Any other state is not considered valid (cutscenes, etc)"""
        return self.session.state == STATE_INGAME and self.loaded

    @property
    def hp(self) -> int:
        return self.player.hp

    @property
    def x(self) -> int:
        return self.player.x

    @property
    def y(self) -> int:
        return self.player.y

    @property
    def level(self) -> int:
        return self.snapshot.level

    @property
    def lives(self) -> int:
        return self.snapshot.lives
