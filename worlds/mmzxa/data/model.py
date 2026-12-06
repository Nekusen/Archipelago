"""The shape of every row of the data tables: one frozen record per kind of row."""

from dataclasses import dataclass, field
from typing import ClassVar

from .missions import Mission

PROGRESSION, USEFUL, FILLER = "progression", "useful", "filler"

GREY, ASHE = 0, 1

E_CRYSTALS, ENERGY_REFILL, WEAPON_REFILL, EXTRA_LIFE = "e_crystals", "energy_refill", "weapon_refill", "extra_life"

DISK, WARP, BOSS, MISSION = "disk", "warp", "boss", "mission"
LIFE_UP, SUB_TANK, WEAPON_ENERGY_UP = "life_up", "sub_tank", "weapon_energy_up"
PICKUP_1UP, PICKUP_CRYSTAL, PICKUP_ENERGY, PICKUP_WEAPON = (
    "pickup_1up",
    "pickup_crystal",
    "pickup_energy",
    "pickup_weapon",
)
PICKUP_CATEGORIES = (PICKUP_1UP, PICKUP_CRYSTAL, PICKUP_ENERGY, PICKUP_WEAPON)

MISSION_OFFERED, MISSION_DONE = 1, 0xFF

EDGE_DOOR, EDGE_INTERNAL, EDGE_PLATFORM = "door", "internal", "platform"
EDGE_SCRIPT, EDGE_CONSOLE, EDGE_WARP = "script", "console", "warp"


@dataclass(frozen=True, kw_only=True)
class Form:
    dna: int
    owned_flag: int
    form_id: int


@dataclass(frozen=True, kw_only=True)
class Boss:
    defeated_flag: int


@dataclass(frozen=True, kw_only=True)
class ItemData:
    id: int
    classification: ClassVar[str] = PROGRESSION


@dataclass(frozen=True, kw_only=True)
class FormItem(ItemData):
    form: Form


@dataclass(frozen=True, kw_only=True)
class HumanFormItem(ItemData):
    character: int


@dataclass(frozen=True, kw_only=True)
class TransportItem(ItemData):
    room: str


@dataclass(frozen=True, kw_only=True)
class KeyItem(ItemData):
    flag: int
    after_mission: Mission | None = None


@dataclass(frozen=True, kw_only=True)
class UpgradeItem(ItemData):
    copies: int
    classification: ClassVar[str] = USEFUL


@dataclass(frozen=True, kw_only=True)
class ChipItem(ItemData):
    """A chip of the Item menu; its flag lists it switched off, and the player chooses to equip it."""

    flag: int
    classification: ClassVar[str] = USEFUL


@dataclass(frozen=True, kw_only=True)
class GoalItem(ItemData):
    """The item the goal requirement counts. The options decide how many the pool has of it."""


@dataclass(frozen=True, kw_only=True)
class FillerItem(ItemData):
    effect: str
    weight: int
    amount: int = 0
    classification: ClassVar[str] = FILLER


@dataclass(frozen=True, kw_only=True)
class LocationData:
    id: int
    room: str | None = None
    pos: tuple[int, int] | None = None
    index: int | None = None
    active: bool = True
    category: str


@dataclass(frozen=True, kw_only=True)
class DiskLocation(LocationData):
    flag: int
    category: str = field(default=DISK, init=False)


@dataclass(frozen=True, kw_only=True)
class UpgradeLocation(LocationData):
    slot: int


@dataclass(frozen=True, kw_only=True)
class WarpLocation(LocationData):
    category: str = field(default=WARP, init=False)


@dataclass(frozen=True, kw_only=True)
class BossLocation(LocationData):
    boss: Boss
    category: str = field(default=BOSS, init=False)


@dataclass(frozen=True, kw_only=True)
class MissionLocation(LocationData):
    mission: Mission
    bosses: tuple[Boss, ...]
    after_bosses: int
    offer: bool = True
    done_at: int = MISSION_DONE
    category: str = field(default=MISSION, init=False)


@dataclass(frozen=True, kw_only=True)
class PickupLocation(LocationData):
    pass


@dataclass(frozen=True, kw_only=True)
class Room:
    level: int
    label: str
    size: tuple[int, int]


@dataclass(frozen=True, kw_only=True)
class Spot:
    room: str
    pos: tuple[int, int]


@dataclass(frozen=True, kw_only=True)
class Door:
    name: str
    src: str
    dst: str
    kind: str
    pos: tuple[int, int] | None
    dst_pos: tuple[int, int] | None
    gate: int | None = None
