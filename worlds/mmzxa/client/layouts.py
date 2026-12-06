"""The structures of the game's RAM the client works on, declared field by field."""

from collections.abc import Iterable

from ..data.addresses import (
    BLOCK_LEN,
    CHECKPOINT_BLOCK,
    CHECKPOINT_SNAPSHOT,
    CLIENT_STATE,
    CLIENT_STATE_LEN,
    DEATH_COUNT_LEN,
    DEATH_COUNT_RAM,
    DNA_LIST,
    DNA_LIST_LEN,
    FORM_CURRENT,
    FORM_REQUEST,
    FRONT_END_MODE,
    HUMAN_FORM_CELL,
    LIVE_BLOCK,
    MISSION_STATE,
    MISSIONS_CLOSED,
    PLAYER,
    PLAYER_PTR,
    PLAYER_SNAPSHOT,
    SCENE_SCRIPT_FLAGS,
    SESSION_STATE,
    WEAPON_ENERGY_UPS_RAM,
)
from .structs import U8, U16, U32, Fixed, Raw, Struct, byte_at


class Snapshot(Struct):
    """What the game keeps of the player from room to room; a respawn restores it from its checkpoint copy."""

    SIZE = 0x80
    BASES = (PLAYER_SNAPSHOT, CHECKPOINT_SNAPSHOT)
    x = Fixed(0x00)
    y = Fixed(0x04)
    level = U8(0x08)  # index of the level the player is in
    lives = U8(0x10)
    e_crystals = U32(0x14)
    max_hp = U8(0x1A)
    life_ups = U8(0x1B)  # bit n: Life Up n collected
    sub_tanks = U8(0x1C)  # low nibble: tanks owned; high nibble: Sub Tanks collected (patched ROM)
    # the one gauge every form draws on refills by itself all the time, and the client only ever fills it
    weapon_energy = U8(0x4C, guard=False)


class PlayerEntity(Struct):
    """The player's entity up to its snapshot, which is a structure of its own."""

    SIZE = 0x170
    BASES = (PLAYER,)
    # flags, state, substate and phase move with every animation, and the client only ever sets them
    state = Raw(0x10, 4, guard=False)
    x = Fixed(0x60)
    y = Fixed(0x64)
    action = U8(0x7C)  # what the player is doing
    hp = U16(0xB6)
    forced_transform = U8(0x168)  # an interaction is waiting for the transformation it forced


class Session(Struct):
    """The state word of the session with its two companions: a load is asked for by writing the three."""

    SIZE = 12
    BASES = (SESSION_STATE,)
    state = U32(0)
    companions = Raw(4, 8)

    @property
    def mode(self) -> int:
        return self.state & 0xFF

    @property
    def phase(self) -> int:
        """Of the game's mode: new game, start, respawn, play, death..."""
        return self.state >> 8 & 0xFF


class TransformRequest(Struct):
    """Writing a form id here transforms the player."""

    SIZE = 4
    BASES = (FORM_REQUEST,)
    form = U32(0)


class FrontEnd(Struct):
    """The title's own state: whether the game on screen is the player's or one of its demos."""

    SIZE = 1
    BASES = (FRONT_END_MODE,)
    mode = U8(0)


class PlayerPointer(Struct):
    """Points at the player's entity once a game is loaded."""

    SIZE = 4
    BASES = (PLAYER_PTR,)
    value = U32(0)


class SceneScript(Struct):
    SIZE = 1
    BASES = (SCENE_SCRIPT_FLAGS,)
    flags = U8(0)


class DeathCount(Struct):
    """The deaths a game with infinite lives counts since boot."""

    SIZE = DEATH_COUNT_LEN
    BASES = (DEATH_COUNT_RAM,)
    value = U16(0)


class SaveBlock(Struct):
    """The save block: the game's flags, then its bytes of progress; a level load restores it from its checkpoint."""

    SIZE = BLOCK_LEN
    BASES = (LIVE_BLOCK, CHECKPOINT_BLOCK)
    form = U8(FORM_CURRENT - LIVE_BLOCK)
    human_cell = U8(HUMAN_FORM_CELL - LIVE_BLOCK)
    dna_list = Raw(DNA_LIST - LIVE_BLOCK, DNA_LIST_LEN)

    @staticmethod
    def flag_field(flag: int) -> U8:
        """The byte that holds a flag."""
        return byte_at(flag >> 3)

    @staticmethod
    def mission_field(mission: int) -> U8:
        """The byte of a story mission."""
        return byte_at(MISSION_STATE - LIVE_BLOCK + mission)

    def flag(self, flag: int) -> bool:
        return bool(self.get(self.flag_field(flag)) & (1 << (flag & 7)))

    def set_flag(self, flag: int, on: bool = True) -> None:
        field = self.flag_field(flag)
        mask = 1 << (flag & 7)
        # on top of what was already assigned to this byte, so its other flags are kept
        value = self.get(field)
        self.put(field, value | mask if on else value & ~mask & 0xFF)

    def set_flags(self, on: Iterable[int] = (), off: Iterable[int] = ()) -> None:
        """Set and clear several flags; one named in both lists ends up cleared."""
        for flag in on:
            self.set_flag(flag)
        for flag in off:
            self.set_flag(flag, False)

    def mission(self, mission: int) -> int:
        return self.get(self.mission_field(mission))

    def set_mission(self, mission: int, value: int) -> None:
        self.put(self.mission_field(mission), value)


class ClientState(Struct):
    """What the client keeps inside the save block, in a stretch the game never touches: it travels with the save."""

    SIZE = CLIENT_STATE_LEN
    BASES = (CLIENT_STATE, CLIENT_STATE + CHECKPOINT_BLOCK - LIVE_BLOCK)
    magic = Raw(0, 4)
    applied = U16(4)  # consumables already given to this save
    biometal_ups = U8(WEAPON_ENERGY_UPS_RAM - CLIENT_STATE)
    missions_closed = U32(MISSIONS_CLOSED - CLIENT_STATE)

    def is_mission_closed(self, mission: int) -> bool:
        return bool(self.missions_closed & (1 << mission))

    def close_mission(self, mission: int) -> None:
        self.missions_closed |= 1 << mission
