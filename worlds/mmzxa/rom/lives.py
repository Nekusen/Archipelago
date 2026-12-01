"""Infinite lives: a death never costs a life and never ends in a Game Over."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The respawn routine no longer turns to Game Over, takes a life or gives one back for a quest
INFINITE_LIVES_PATCH = asm_data.LIVES_HOOKS

# The client told a death by the life it cost: the call that took it now counts the death
# in a halfword that starts every boot at zero
DEATH_COUNT_CAVES = asm_data.LIVES_CAVES
DEATH_COUNT_RAM = asm_data.SYMBOLS["death_count"]
DEATH_COUNT_LEN = 2


def patch_infinite_lives(arm9: Arm9) -> None:
    """Respawn after every death with the lives count untouched, counting the deaths."""
    assert DEATH_COUNT_RAM % 2 == 0
    assert DEATH_COUNT_RAM + DEATH_COUNT_LEN <= PICKUP_TABLE_ADDR + CAVES_END
    write_blocks(arm9, INFINITE_LIVES_PATCH, DEATH_COUNT_CAVES)
