"""Patches around picking things up: the pickup mailbox, pickups that stand for a multiworld
item, and the guard that keeps a pending refill in one piece."""

from . import asm_data
from .arm9 import Arm9, write_blocks
from .table import CAVES_END, CAVES_OFF, PICKUP_TABLE_ADDR

# The caves live in the code stretch of the pickup table section (table.py), whose routines
# they call; the section is baked into every ROM, table or not.
CAVES_RAM = PICKUP_TABLE_ADDR + CAVES_OFF
CAVES_END_RAM = PICKUP_TABLE_ADDR + CAVES_END

# Pickup mailbox: layout refills respawn and keep no flag, so the cave hooked into
# the refill think records each one collected in the pickup table's `collected`
# bitmap, which the client polls.
PICKUP_MAILBOX_PATCH = asm_data.PICKUP_MAILBOX_HOOKS
PICKUP_MAILBOX_CAVES = asm_data.PICKUP_MAILBOX_CAVES

# Refill cut guard: a weapon hit breaks a large refill into pieces and releases it,
# which would lose the location it stands for. The cut block's first call goes
# through the cave, which forgets the hit while the location is pending.
REFILL_CUT_PATCH = asm_data.REFILL_CUT_HOOKS
REFILL_CUT_CAVES = asm_data.REFILL_CUT_CAVES

# PICKUP_AP: a pickup standing for a pending multiworld location (the pickup table's
# gate) skips its vanilla effect, popup and label; it only chimes. The disk keeps
# writing its flag, the detection, and the upgrades keep their grant.
PICKUP_AP_PATCH = asm_data.PICKUP_AP_HOOKS
PICKUP_AP_CAVES = asm_data.PICKUP_AP_CAVES


def in_caves(caves) -> bool:
    """Whether every cave lies inside the stretch of the section kept for them."""
    return all(CAVES_RAM <= ram and ram + len(code) <= CAVES_END_RAM for ram, code in caves)


def patch_pickup_mailbox(arm9: Arm9) -> None:
    """Record each collected layout refill in the pickup table's `collected` bitmap."""
    assert in_caves(PICKUP_MAILBOX_CAVES)
    write_blocks(arm9, PICKUP_MAILBOX_PATCH, PICKUP_MAILBOX_CAVES)


def patch_refill_cut(arm9: Arm9) -> None:
    """Keep a refill that stands for a pending location in one piece when a weapon hits it."""
    assert in_caves(REFILL_CUT_CAVES)
    write_blocks(arm9, REFILL_CUT_PATCH, REFILL_CUT_CAVES)


def patch_pickup_ap(arm9: Arm9) -> None:
    """Make a pickup that stands for a pending multiworld location skip its vanilla effect; it only chimes."""
    assert in_caves(PICKUP_AP_CAVES)
    write_blocks(arm9, PICKUP_AP_PATCH, PICKUP_AP_CAVES)
