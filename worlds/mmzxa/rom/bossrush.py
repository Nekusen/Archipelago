"""The boss rush of Ouroboros 2: the locks that make it a gate, and the option that skips it."""

from . import asm_data
from .overlays import one_overlay, patch_overlay

# The room shuts its doors with the two flags that also mean "scene in progress", which the door
# code gave up so that no scene seals a room (doors.py). The rush is the one place that must stay
# sealed, so its handler writes the two flags the doors read instead: same bits, one byte lower.
BOSS_RUSH_OVERLAY, RUSH_LOCK_PATCH = one_overlay(asm_data.RUSH_LOCK_OVERLAY_HOOKS)

# Once the entrance scene ends, the handler leaves what beating all eight leaves: the rematch flags,
# which turn the capsules off, mission 17 where the room after it expects it (the ending counts on
# it) and itself at rest, so no lock is ever written
SKIP_RUSH_OVERLAY, SKIP_RUSH_PATCH = one_overlay(asm_data.RUSH_SKIP_OVERLAY_HOOKS)
assert SKIP_RUSH_OVERLAY == BOSS_RUSH_OVERLAY


def rush_sites(skip_boss_rush: bool = False) -> list[tuple[int, bytes, bytes]]:
    """(RAM, vanilla, patched) of the overlay writes of the rush."""
    return RUSH_LOCK_PATCH + (SKIP_RUSH_PATCH if skip_boss_rush else [])


def patch_boss_rush(rom: bytearray, skip_boss_rush: bool = False) -> None:
    """Keep the rush sealed with its own flags; with the option, count it as beaten instead."""
    patch_overlay(rom, BOSS_RUSH_OVERLAY, rush_sites(skip_boss_rush))


def overlay_sites(skip_boss_rush: bool = False) -> list[tuple[int, int, bytes, bytes]]:
    """(overlay, RAM, vanilla, patched) of every overlay write of the patch."""
    return [(BOSS_RUSH_OVERLAY, ram, orig, new) for ram, orig, new in rush_sites(skip_boss_rush)]
