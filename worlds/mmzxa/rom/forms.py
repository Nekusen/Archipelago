"""Patches around the forms: the transformation grid without Model A, talking as any form, and
respawning as the form you died as."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The touch screen only offers the transformation grid to a player who owns Model A: the
# button is hidden and its touch ignored otherwise. Any form can be the first one here, so
# both tests go; the grid itself already lists exactly the forms owned.
FORM_GRID_PATCH = asm_data.FORM_GRID_HOOKS

# Talking to an NPC or activating a warp point turns the player into Model A first; switching
# back after every conversation gets old, so most forms talk as they are. Chronoforce keeps the
# transformation: its dialogues hang without it.
INTERACT_PATCH = asm_data.INTERACT_ANY_FORM_HOOKS
INTERACT_CAVES = asm_data.INTERACT_ANY_FORM_CAVES
INTERACT_FORMS_MASK = asm_data.SYMBOLS["INTERACT_FORMS_MASK"]  # one bit per form id: the forms that talk as they are

# Losing a life brings the player back as Model A, whatever the form was; here Model A may not
# even be owned, and the client would only turn the player back after the reload. The respawn
# keeps the form the player died as instead.
RESPAWN_FORM_PATCH = asm_data.RESPAWN_FORM_HOOKS


def patch_form_grid(arm9: Arm9) -> None:
    """Offer the transformation grid whether or not Model A is owned."""
    write_blocks(arm9, FORM_GRID_PATCH)


def patch_interact_any_form(arm9: Arm9) -> None:
    """Let every form but Chronoforce talk, warp and use consoles as it is."""
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in INTERACT_CAVES)
    write_blocks(arm9, INTERACT_PATCH, INTERACT_CAVES)


def patch_respawn_form(arm9: Arm9) -> None:
    """Respawn as the form the player died as."""
    write_blocks(arm9, RESPAWN_FORM_PATCH)
