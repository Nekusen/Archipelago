from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Region

from .logic import document, rules

if TYPE_CHECKING:
    from .world import MMZXALCWorld


def create_regions(world: MMZXALCWorld) -> dict[str, Region]:
    if rules.ERRORS:
        raise ValueError("logic/rules.py was generated from a document with errors. Fix them in the logic editor")
    regions = get_game_regions(world)
    world.multiworld.regions += list(regions.values())
    for name, edge in rules.ENTRANCES.items():
        world.create_entrance(
            regions[edge.src], regions[edge.dst], edge.rule, name, force_creation=name == document.START_ENTRANCE
        )
    return regions


def get_game_regions(world: MMZXALCWorld) -> dict:
    return {name: Region(name, world.player, world.multiworld) for name in rules.REGIONS}
