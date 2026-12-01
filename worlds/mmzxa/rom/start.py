"""The clean start: New Game lands in Hunter's Camp with the player in control, on Normal and as
the character of the YAML whatever the menus say."""

from ..data.rooms import START
from . import asm_data
from .arm9 import Arm9
from .table import CAVES_END, PICKUP_TABLE_ADDR

HUNTERS_CAMP_WORD = 0x6404100A  # level word of Hunter's Camp 1
ARRIVAL_X, ARRIVAL_Y = START.pos  # where the prologue drops the player, in pixels

# The routine that sets up a new game also serves the opening of the title screen, so it is left
# alone: the state table's entry for the menu's New Game points at a cave that fixes the menu choices,
# calls it, and moves the start to the camp, prologue closed and first mission offered, as the arrival scene left them.
NEW_GAME_PATCH = asm_data.START_HOOKS
((NEW_GAME_HOOK_RAM, NEW_GAME_HOOK_ORIG, NEW_GAME_HOOK_NEW),) = NEW_GAME_PATCH
((NEW_GAME_CAVE_RAM, NEW_GAME_CAVE),) = asm_data.START_CAVES
# The cave is assembled for Grey; the low byte of this instruction is the character
NEW_GAME_CAVE_CHARACTER_OFF = asm_data.SYMBOLS["new_game_character"] - NEW_GAME_CAVE_RAM
# The logic starts the player where the cave puts them
assert (ARRIVAL_X << 8).to_bytes(4, "little") + (ARRIVAL_Y << 8).to_bytes(4, "little") in NEW_GAME_CAVE


def new_game_cave(character: int) -> bytes:
    """The cave with the character of the YAML baked in: 0 Grey, 1 Ashe."""
    cave = bytearray(NEW_GAME_CAVE)
    cave[NEW_GAME_CAVE_CHARACTER_OFF] = character & 1
    return bytes(cave)


def patch_clean_start(arm9: Arm9, character: int) -> None:
    """Start a new game in Hunter's Camp, in control, on Normal, as the character of the YAML."""
    assert NEW_GAME_CAVE_RAM + len(NEW_GAME_CAVE) <= PICKUP_TABLE_ADDR + CAVES_END
    arm9.write(NEW_GAME_CAVE_RAM, new_game_cave(character))
    arm9.write(NEW_GAME_HOOK_RAM, NEW_GAME_HOOK_NEW, NEW_GAME_HOOK_ORIG)
