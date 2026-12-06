from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import ItemClassification, Location, Region
from rule_builder.rules import Has

from .constants import GAME_NAME
from .data import AREAS
from .data.locations import BOSSES, DISKS, LOCATIONS, MISSIONS, PICKUPS, UPGRADES, WARPS
from .data.model import (
    BOSS,
    DISK,
    LIFE_UP,
    MISSION,
    PICKUP_CATEGORIES,
    PICKUP_CRYSTAL,
    PICKUP_ENERGY,
    PICKUP_WEAPON,
    SUB_TANK,
    WARP,
    WEAPON_ENERGY_UP,
)
from .items import MMZXAItem
from .logic import rules
from .logic.builder import Spot
from .logic.document import VICTORY

if TYPE_CHECKING:
    from .world import MMZXAWorld

LOCATION_NAME_TO_ID = {name: location.id for name, location in LOCATIONS.items()}


def _get_names(*categories: str) -> set[str]:
    return {name for name, location in LOCATIONS.items() if location.category in categories}


def _get_names_in_area(area: str) -> set[str]:
    return {name for name, location in LOCATIONS.items() if location.room and location.room[0] == area}


LOCATION_GROUPS = {
    "Secret Disks": _get_names(DISK),
    "Life Ups": _get_names(LIFE_UP),
    "Sub Tanks": _get_names(SUB_TANK),
    "Biometal Upgrades": _get_names(WEAPON_ENERGY_UP),
    "Bosses": _get_names(BOSS),
    "Missions": _get_names(MISSION),
    "Warp Points": _get_names(WARP),
    "Pickups": _get_names(*PICKUP_CATEGORIES),
    "Energy Capsules": _get_names(PICKUP_ENERGY),
    "Weapon Energy": _get_names(PICKUP_WEAPON),
    "E-Crystals": _get_names(PICKUP_CRYSTAL),
}

LOCATION_GROUPS |= {area_name: names for area, area_name in AREAS.items() if (names := _get_names_in_area(area))}


class MMZXALocation(Location):
    game = GAME_NAME


def create_all_locations(world: MMZXAWorld, world_regions: dict[str, Region]) -> None:
    _create_disk_locations(world, world_regions)
    _create_mission_locations(world, world_regions)
    _create_boss_locations(world, world_regions)
    _create_upgrade_locations(world, world_regions)
    _create_pickup_locations(world, world_regions)
    _create_warpsanity_locations(world, world_regions)

    for name, item in rules.EVENTS.items():
        _add_events(world, world_regions, name, item)

    world.set_completion_rule(Has(VICTORY))


def _create_disk_locations(world: MMZXAWorld, world_regions: dict) -> None:
    for location_name, disk in DISKS.items():
        _add_location(world, world_regions, location_name, disk.id)


def _create_mission_locations(world: MMZXAWorld, world_regions: dict) -> None:
    for location_name, disk in MISSIONS.items():
        _add_location(world, world_regions, location_name, disk.id)


def _create_boss_locations(world: MMZXAWorld, world_regions: dict) -> None:
    for location_name, disk in BOSSES.items():
        _add_location(world, world_regions, location_name, disk.id)


def _create_upgrade_locations(world: MMZXAWorld, world_regions: dict) -> None:
    for location_name, disk in UPGRADES.items():
        _add_location(world, world_regions, location_name, disk.id)


def _create_pickup_locations(world: MMZXAWorld, world_regions: dict) -> None:
    for location_name, disk in PICKUPS.items():
        _add_location(world, world_regions, location_name, disk.id)


def _create_warpsanity_locations(world: MMZXAWorld, world_regions: dict) -> None:
    if world.options.warpsanity:
        for location_name, disk in WARPS.items():
            _add_location(world, world_regions, location_name, disk.id)


def _add_location(world: MMZXAWorld, world_regions: dict, location_name: str, location_id: int) -> None:
    if not LOCATIONS[location_name].active:
        return
    spot: Spot = rules.LOCATIONS[location_name]
    location = MMZXALocation(world.player, location_name, location_id, world_regions[spot.region])
    world.set_rule(location, spot.rule)
    world_regions[spot.region].locations.append(location)


def _add_events(world: MMZXAWorld, world_regions: dict, location_name: str, item_name: str) -> None:
    spot: Spot = rules.LOCATIONS[location_name]
    location = MMZXALocation(world.player, location_name, None, world_regions[spot.region])
    location.place_locked_item(MMZXAItem(item_name, ItemClassification.progression, None, world.player))
    world.set_rule(location, spot.rule)
    world_regions[spot.region].locations.append(location)
