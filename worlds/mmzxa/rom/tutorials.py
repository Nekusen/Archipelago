"""Forced tutorials are skipped: a seed rarely hands out the form a tutorial asks for."""

from . import asm_data
from .overlays import one_overlay, patch_overlay

# A scene instruction that does nothing: a wait of zero frames
SCRIPT_NOP = bytes.fromhex("0101000000000000")

# After Buckfire's victory scene the Train 2 handler writes the boss flags and then plays the
# exit scene, in that order (it gets no turn once a scene asks for the room change), and a
# START skip of the victory resumes at the flags too. The scene loses its practice targets.
ATRANS_TUTORIAL_OVERLAY, ATRANS_HANDLER_PATCH = one_overlay(asm_data.TUTORIALS_OVERLAY_HOOKS)
ATRANS_TUTORIAL_PATCH = ATRANS_HANDLER_PATCH + [
    # (RAM, vanilla, patched): records of the scene script
    (0x021BF2D0, bytes.fromhex("0b030000b8e71b02"), SCRIPT_NOP),  # spawn the first target
    (0x021BF2D8, bytes.fromhex("0b040000f8e71b02"), SCRIPT_NOP),  # spawn the second target
    (0x021BF3D8, bytes.fromhex("1701000014100000"), SCRIPT_NOP),  # "let's try A-Trans" dialogue
]


def patch_atrans_tutorial(rom: bytearray) -> None:
    """Skip the A-Trans practice after Buckfire; the player goes straight back to Train 1."""
    patch_overlay(rom, ATRANS_TUTORIAL_OVERLAY, ATRANS_TUTORIAL_PATCH)


def overlay_sites() -> list[tuple[int, int, bytes, bytes]]:
    """(overlay, RAM, vanilla, patched) of every overlay write of the patch."""
    return [(ATRANS_TUTORIAL_OVERLAY, ram, orig, new) for ram, orig, new in ATRANS_TUTORIAL_PATCH]
