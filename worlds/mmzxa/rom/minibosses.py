"""Mini-bosses that stay beaten: once they fall, or from the start, by the player's option."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, PICKUP_TABLE_ADDR

MODE_OFF, MODE_AFTER_FIRST_DEFEAT, MODE_ALWAYS = 0, 1, 2

# Room -> the flag its handler sets when the mini-boss falls and looks at before starting the fight.
# The game clears the area flags on every change of area; Tower of Verdure 2 is left out because
# its mini-boss breaks the floors to the rooms below and has to be there on every visit.
AREA_FLAGS = {"e02": 33, "g02": 34, "i02": 36, "n04": 37, "m03": 38}
SAVED_FLAGS = {"j03": 230, "j02": 231}
SKIPPED_ROOMS = frozenset(AREA_FLAGS) | frozenset(SAVED_FLAGS)

# The caves carry both sets as the masks of their bytes of the flag bitfield
assert asm_data.SYMBOLS["AREA_FLAGS_MASK"] == sum(1 << (flag & 7) for flag in AREA_FLAGS.values())
assert asm_data.SYMBOLS["SAVED_FLAGS_MASK"] == sum(1 << (flag & 7) for flag in SAVED_FLAGS.values())
assert len({flag >> 3 for flag in AREA_FLAGS.values()}) == len({flag >> 3 for flag in SAVED_FLAGS.values()}) == 1

# Each mode hooks the routine that enters a level at its own site; only one cave is ever written
((MINIBOSS_CAVE_RAM, MINIBOSS_KEEP_CAVE),) = asm_data.MINIBOSS_KEEP_CAVES
((_, MINIBOSS_SKIP_CAVE),) = asm_data.MINIBOSS_SKIP_CAVES
CAVE_BY_MODE = {MODE_AFTER_FIRST_DEFEAT: MINIBOSS_KEEP_CAVE, MODE_ALWAYS: MINIBOSS_SKIP_CAVE}
HOOKS_BY_MODE = {MODE_AFTER_FIRST_DEFEAT: asm_data.MINIBOSS_KEEP_HOOKS, MODE_ALWAYS: asm_data.MINIBOSS_SKIP_HOOKS}


def keep_hook() -> tuple[int, bytes, bytes]:
    """(RAM, vanilla, patched) of after_first_defeat: the clear puts back the flags that were set."""
    return HOOKS_BY_MODE[MODE_AFTER_FIRST_DEFEAT][0]


def skip_hook() -> tuple[int, bytes, bytes]:
    """(RAM, vanilla, patched) of always: every load sets the flags before the room handler runs."""
    return HOOKS_BY_MODE[MODE_ALWAYS][0]


def miniboss_sites(mode: int = MODE_OFF) -> list[tuple[int, bytes, bytes]]:
    """(RAM, vanilla, patched) of the hook the mode writes; none when the option is off."""
    return list(HOOKS_BY_MODE.get(mode, ()))


def patch_minibosses(arm9: Arm9, mode: int = MODE_OFF) -> None:
    """Keep the mini-bosses beaten as the mode says; nothing is written when it is off."""
    if mode == MODE_OFF:
        return
    cave = CAVE_BY_MODE[mode]
    assert MINIBOSS_CAVE_RAM + len(cave) <= PICKUP_TABLE_ADDR + CAVES_END
    write_blocks(arm9, HOOKS_BY_MODE[mode], [(MINIBOSS_CAVE_RAM, cave)])
