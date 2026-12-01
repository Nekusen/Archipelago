"""Warp points as checks: a warp point paid for is not the same as a destination open."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The map reads "destination open" from one flag per level; the warp point entity reads and
# writes that same flag when the player pays. With warpsanity the entity is pointed at a flag
# range of its own, so paying sends the check while the map keeps waiting for the item.
WARP_POINT_PATCH = asm_data.WARPS_HOOKS
WARP_BOUGHT_FLAG_BASE = asm_data.SYMBOLS["WARP_FLAG_BASE_BOUGHT"]  # + level: the warp point was paid for

# Only an active point serves an arrival by transport, and with the base moved a point is active
# only once bought: the caves serve the arrival on a point for sale too, and put it back for sale
# once the beam ends unless it was bought.
WARP_POINT_CAVES = asm_data.WARPS_CAVES


def patch_warp_points(arm9: Arm9) -> None:
    """Make every warp point pay into its own flag, leaving the map's flag to the client."""
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in WARP_POINT_CAVES)
    write_blocks(arm9, WARP_POINT_PATCH, WARP_POINT_CAVES)
