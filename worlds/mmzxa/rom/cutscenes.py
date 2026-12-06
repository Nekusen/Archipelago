"""Patches around the cutscenes: START skips a scene the first time too, and scripted walks finish with any form."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .overlays import patch_overlay
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The game lets START skip the part of a scene it marks as skippable, once that scene has been seen
SKIP_CUTSCENES_PATCH = asm_data.SKIP_CUTSCENES_HOOKS
(SKIP_CUTSCENES_CAVE_RAM, SKIP_CUTSCENES_CAVE), = asm_data.SKIP_CUTSCENES_CAVES


def patch_skip_cutscenes(arm9: Arm9) -> None:
    """Let START skip every scene the game makes skippable, seen before or not."""
    assert SKIP_CUTSCENES_CAVE_RAM + len(SKIP_CUTSCENES_CAVE) <= PICKUP_TABLE_ADDR + CAVES_END
    write_blocks(arm9, SKIP_CUTSCENES_PATCH, asm_data.SKIP_CUTSCENES_CAVES)


# A scene walks the player to a point by holding a direction on its own pad; only the human form
# and Model A climb the ledge the train scene expects, and any other form would stand against it
# for ever. A player that has not moved for half a second during a scripted walk is put at the target.
SCENE_WALK_PATCH = asm_data.SCENE_WALKS_HOOKS
SCENE_WALK_CAVES = asm_data.SCENE_WALKS_CAVES
# The three words the cave keeps between calls: last x, last y, calls without a change
SCENE_WALK_SCRATCH_RAM = asm_data.SYMBOLS["scene_walk_scratch"]
SCENE_WALK_SCRATCH_LEN = 12


def scene_walk_sites() -> list[tuple[int, bytes, bytes]]:
    """(RAM, vanilla, patched) of the three walk hooks."""
    return list(SCENE_WALK_PATCH)


def patch_scene_walks(arm9: Arm9) -> None:
    """Finish a scripted walk the player's form cannot make."""
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in SCENE_WALK_CAVES)
    write_blocks(arm9, SCENE_WALK_PATCH, SCENE_WALK_CAVES)


# The train entrance scene was written for the human form, all a player could be there: besides the
# ledge it poses the player in a way the Pseudoroids cannot take and waits for ever. Its opening pause
# becomes a transformation into the human form; the scene turns the player into Model A later on its own.
TRAIN_SCENE_OVERLAY = 77
TRAIN_SCENE_PATCH = [
    # (RAM, vanilla, patched)
    (0x021BFDA4, bytes.fromhex("010100005a000000"), bytes.fromhex("1a0d000000000000")),
]


def patch_train_scene(rom: bytearray) -> None:
    """Start the train entrance scene as the human form, whatever the player arrived as."""
    patch_overlay(rom, TRAIN_SCENE_OVERLAY, TRAIN_SCENE_PATCH)


def overlay_sites() -> list[tuple[int, int, bytes, bytes]]:
    """(overlay, RAM, vanilla, patched) of every overlay write of the patch."""
    return [(TRAIN_SCENE_OVERLAY, ram, orig, new) for ram, orig, new in TRAIN_SCENE_PATCH]
