"""Quick travel: SELECT opens the game's own Target Area map anywhere in the field."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The Transerver map only opens from a console: SELECT with the player in control opens it
# through a cave on the game tick's pad read, and a chosen destination starts the console's own
# trip. A trip also drops the two flags that shut every door, which a boss room leaves set, so
# the camp is never found locked; the console's trip runs through the same departure cave.
TRAVEL_PATCH = asm_data.TRAVEL_HOOKS
TRAVEL_CAVES = asm_data.TRAVEL_CAVES
TRAVEL_WORK_RAM = asm_data.SYMBOLS["travel_work"]  # u8 state, u8 frames left, u8 node
TRAVEL_WORK_LEN = 3


def patch_quick_travel(arm9: Arm9) -> None:
    """Let SELECT open the Target Area map from anywhere the player is in control."""
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in TRAVEL_CAVES)
    write_blocks(arm9, TRAVEL_PATCH, TRAVEL_CAVES)
