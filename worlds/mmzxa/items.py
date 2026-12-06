from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification
from Options import OptionError

from .constants import GAME_NAME
from .data.forms import HUMAN_FORM_ID
from .data.items import AREA_ACCESS_ITEMS, CHIPS, FILLERS, FORMS, HUMAN_FORMS, ITEMS, KEYS, UPGRADES, WARP_POINT_ITEMS
from .data.model import FILLER, PROGRESSION, USEFUL
from .logic import rules
from .logic.document import DISK_ITEM
from .options import SECRET_DISKS, MMZXAOptions

if TYPE_CHECKING:
    from .world import MMZXAWorld

ITEM_NAME_TO_ID = {name: item.id for name, item in ITEMS.items()}

CLASSIFICATION = {
    PROGRESSION: ItemClassification.progression,
    USEFUL: ItemClassification.useful,
    FILLER: ItemClassification.filler,
}
ITEM_CLASSIFICATIONS = {name: CLASSIFICATION[item.classification] for name, item in ITEMS.items()}

ITEM_GROUPS = {
    "Forms": {*FORMS, *HUMAN_FORMS},
    "Warp Points": set(WARP_POINT_ITEMS),
    "Area Access": set(AREA_ACCESS_ITEMS),
    "Keys": set(KEYS),
    "Upgrades": set(UPGRADES),
    "Chips": set(CHIPS),
    "Filler": set(FILLERS),
}

USEFUL_PROMOTED_ITEMS = frozenset(rules.COUNTED_ITEMS)
RED_CARD_KEY = "Red Card Key"
HUMAN_ITEM_BY_CHARACTER = {item.character: name for name, item in HUMAN_FORMS.items()}
FORM_ITEM_NAMES = {item.id: name for name, item in FORMS.items()}


class MMZXAItem(Item):
    game = GAME_NAME


def create_items(world: MMZXAWorld) -> None:
    starting_items = _get_starting_items(world)
    world_items = _get_world_items(world, starting_items)

    for item_name in starting_items:
        world.multiworld.push_precollected(world.create_item(item_name))

    pool = [world.create_item(name) for name in world_items]

    location_count = len(world.multiworld.get_unfilled_locations(world.player))
    remaining = location_count - len(pool)
    if remaining < 0:
        raise OptionError(f"[{world.player_name}] {len(pool)} items for {location_count} locations")
    pool += [world.create_filler() for _ in range(remaining)]
    world.multiworld.itempool += pool


def disk_counts(options: MMZXAOptions) -> tuple[int, int]:
    if SECRET_DISKS not in options.goal_requirements:
        return 0, 0
    required = options.required_secret_disks.value
    return required, max(options.total_secret_disks.value, required)


def _get_starting_items(world: MMZXAWorld) -> list[str]:
    starting_items = []
    starting_form = world.options.starting_form.value
    if starting_form == HUMAN_FORM_ID:
        starting_items.append(HUMAN_ITEM_BY_CHARACTER[world.options.character.value])
    else:
        for name, item in FORMS.items():
            if item.form.dna == starting_form:
                starting_items.append(name)
    if world.options.start_with_red_card_key:
        starting_items.append(RED_CARD_KEY)
    return starting_items


def _get_world_items(world: MMZXAWorld, starting_items: list[str]) -> list[str]:
    world_items = [
        *_get_disk_items(world),
        *_get_form_items(world),
        HUMAN_ITEM_BY_CHARACTER[world.options.character.value],
        *_get_keys_items(world),
        *_get_upgrades_items(world),
        *_get_warp_items(world),
        *_get_chip_items(world),
    ]
    for item in starting_items:
        world_items.remove(item)
    return world_items


def _get_disk_items(world: MMZXAWorld) -> list[str]:
    if SECRET_DISKS not in world.options.goal_requirements:
        return []
    _, total = disk_counts(world.options)
    return [DISK_ITEM for _ in range(total)]


def _get_form_items(world: MMZXAWorld) -> list[str]:
    return list(FORMS.keys())


def _get_keys_items(world: MMZXAWorld) -> list[str]:
    return list(KEYS.keys())


def _get_upgrades_items(world: MMZXAWorld) -> list[str]:
    return [name for name, upgrade in UPGRADES.items() for _ in range(upgrade.copies)]


def _get_warp_items(world: MMZXAWorld) -> list[str]:
    return WARP_POINT_ITEMS if world.options.warpsanity else AREA_ACCESS_ITEMS


def _get_chip_items(world: MMZXAWorld) -> list[str]:
    return list(CHIPS.keys())


def create_item_with_correct_classification(world: MMZXAWorld, name: str) -> MMZXAItem:
    classification = CLASSIFICATION[ITEMS[name].classification]
    if name in USEFUL_PROMOTED_ITEMS or name in world.boss_progression_items:
        classification = ItemClassification.progression
    if name == DISK_ITEM:
        classification = ItemClassification.progression_skip_balancing
    return MMZXAItem(name, classification, world.item_name_to_id[name], world.player)
