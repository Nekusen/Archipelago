"""Doors that never shut on a scene: the door code reads the boss rush's locks, not the "scene in progress" flags."""

from . import asm_data
from .arm9 import Arm9, write_blocks

# Two save flags mean "scene in progress" and shut every door without the matching role bit, which
# seals a boss room until its boss falls. Rooms are entered in any order here, so a player who warped
# in must be able to walk back out. The door code reads two other flags instead, same bits one byte
# lower, and only the boss rush of Ouroboros 2 sets those (bossrush.py).
SCENE_LOCK_PATCH = asm_data.DOORS_HOOKS


def patch_scene_locks(arm9: Arm9) -> None:
    """Keep every door and shutter open whether or not a scene is in progress."""
    write_blocks(arm9, SCENE_LOCK_PATCH)
