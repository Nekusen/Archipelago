"""Patches that tell a collected upgrade from an owned one: Life Ups, Sub Tanks and Biometal Upgrades."""

from . import asm_data
from .arm9 import Arm9, write_blocks

# Life Up: the pickup marks its slot as collected and raises the maximum HP by itself. The
# raise is dropped; the client sets the maximum from the Life Ups received.
LIFE_UP_PATCH = asm_data.LIFE_UPS_HOOKS

# Sub Tank: the byte of owned tanks doubled as the record of which pickups were collected. The
# pickup and its spawn gate use the high nibble (bit 4 + slot) instead; the low nibble is the
# client's. The gate keeps its subtraction: Biometal Upgrades go through the same test.
SUB_TANK_PATCH = asm_data.SUB_TANKS_HOOKS
SUB_TANK_COLLECTED_SHIFT = 4

# Biometal Upgrade: the game derives the capacity from the four "collected" flags, read through
# a literal. The literal points at a byte of the client state instead, in a stretch of the save
# block nothing else uses; the routine counts bits 2 to 5 of the byte past the literal.
WEAPON_ENERGY_UPS_PATCH = asm_data.WEAPON_ENERGY_UPS_HOOKS
WEAPON_ENERGY_UPS_RAM = asm_data.SYMBOLS["WEAPON_ENERGY_UPS"]
WEAPON_ENERGY_UPS_SHIFT = 2
WEAPON_ENERGY_BYTE_PAST_LITERAL = 5


def patch_life_ups(arm9: Arm9) -> None:
    """Record a collected Life Up without raising the maximum HP."""
    write_blocks(arm9, LIFE_UP_PATCH)


def patch_sub_tanks(arm9: Arm9) -> None:
    """Record a collected Sub Tank in the high nibble instead of handing out the tank."""
    write_blocks(arm9, SUB_TANK_PATCH)


def patch_weapon_energy_ups(arm9: Arm9) -> None:
    """Count the Biometal Upgrades the client grants, not the ones collected."""
    write_blocks(arm9, WEAPON_ENERGY_UPS_PATCH)
