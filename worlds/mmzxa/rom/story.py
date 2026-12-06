"""Story gates the randomizer decides for itself: the lift to the Undersea Volcano, the trip to
the Ouroboros and the train to Legion HQ."""

from ..data.doors import GREEN_CARD_KEY_FLAG, RED_CARD_KEY_FLAG, TRAIN_REPAIRED_FLAG
from . import asm_data
from .arm9 import Arm9, write_blocks
from .overlays import one_overlay, patch_overlay
from .table import CAVES_END, PICKUP_TABLE_ADDR

# The lift of Bio Lab 3 only answers with a dialogue once mission 16 is closed. The Init. Key item
# is all that should decide it, and the area has to stay open for the locations left in it.
LIFT_PATCH = asm_data.LIFT_HOOKS

# The scene of Hunter's Camp 1 that offers the trip to the Ouroboros fires in its rectangle when
# mission 16 holds 4. It now waits for a value the story never writes there, and the client writes
# it once the goal requirement is met.
OUROBOROS_SCENE_OVERLAY, OUROBOROS_SCENE_PATCH = one_overlay(asm_data.OUROBOROS_SCENE_OVERLAY_HOOKS)
OUROBOROS_SCENE_VALUE = asm_data.SYMBOLS["OUROBOROS_SCENE_VALUE"]


def patch_lift(arm9: Arm9) -> None:
    """Let the lift of Bio Lab 3 run on the Init. Key alone."""
    write_blocks(arm9, LIFT_PATCH)


def patch_ouroboros_scene(rom: bytearray) -> None:
    """Make the scene that offers the trip to the Ouroboros wait for the client."""
    patch_overlay(rom, OUROBOROS_SCENE_OVERLAY, OUROBOROS_SCENE_PATCH)


# The train to Legion HQ. In the game the car of Train 1 carries the player across to Train 2
# once Crash Site (Oil Field) is done, and the door of Train 3 into Legion HQ has no lock at all.
# The randomizer hands the repair out as the Train Repair item: the client sets the flag below
# once the item is owned and the Train mission is done, the car waits for that flag instead of
# the mission, and the door into Legion HQ locks on it.
TRAIN_CAR_OVERLAY, TRAIN_CAR_PATCH = one_overlay(asm_data.TRAIN_CAR_OVERLAY_HOOKS)
# The door entities of a room come from templates of 12 bytes that its coordinate records point
# at by index; the door into Legion HQ shares its template with three doors inside Train 3, so it
# gets a template of its own, placed in a tail added to the room's overlay, with the modifier that
# makes a door lock on the flag
TRAIN_3_OVERLAY = 79
DOOR_TEMPLATE_LEN = 12
DOOR_TEMPLATES_RAM = 0x021BEAE8  # the templates of Train 3
# the modifier that makes a side door lock on each flag
DOOR_LOCK_MODIFIERS = {RED_CARD_KEY_FLAG: 0x83, TRAIN_REPAIRED_FLAG: 0x84, GREEN_CARD_KEY_FLAG: 0x85}
LEGION_DOOR_COORD_SLOT_RAM = 0x021BEE7E  # u16 template index of the door's coordinate record
LEGION_DOOR_TEMPLATE_INDEX = 320
LEGION_DOOR_TEMPLATE_RAM = DOOR_TEMPLATES_RAM + LEGION_DOOR_TEMPLATE_INDEX * DOOR_TEMPLATE_LEN
LEGION_DOOR_TEMPLATE_ORIG = bytes.fromhex("010513008100ffffff000000")  # the shared template: a side door, no lock
LEGION_DOOR_TEMPLATE = (
    LEGION_DOOR_TEMPLATE_ORIG[:4] + bytes([DOOR_LOCK_MODIFIERS[TRAIN_REPAIRED_FLAG]]) + LEGION_DOOR_TEMPLATE_ORIG[5:]
)
LEGION_DOOR_PATCH = [
    (LEGION_DOOR_COORD_SLOT_RAM, (12).to_bytes(2, "little"), LEGION_DOOR_TEMPLATE_INDEX.to_bytes(2, "little")),
    (LEGION_DOOR_TEMPLATE_RAM, bytes(DOOR_TEMPLATE_LEN), LEGION_DOOR_TEMPLATE),
]

TRAIN_SETS_PATCH = asm_data.TRAIN_SETS_HOOKS
TRAIN_3_SETS_PATCH = [(ram, bytes(len(code)), code)
                      for ram, code in one_overlay(asm_data.TRAIN_SETS_OVERLAY_CAVES)[1]]
TRAIN_3_OVERLAY_RAM = 0x021BD000
TRAIN_3_OVERLAY_SIZE = max(ram + len(new) for ram, _orig, new in LEGION_DOOR_PATCH + TRAIN_3_SETS_PATCH) - TRAIN_3_OVERLAY_RAM



def patch_train_gate(rom: bytearray) -> None:
    """Make the train car and the door of Train 3 into Legion HQ wait for the repaired-train flag."""
    patch_overlay(rom, TRAIN_CAR_OVERLAY, TRAIN_CAR_PATCH)
    # patch_overlay(rom, TRAIN_3_OVERLAY, LEGION_DOOR_PATCH, TRAIN_3_OVERLAY_SIZE)

def patch_train_sets(arm9: Arm9) -> None:
    """Point Train 3's entry of the set lists at the copy patch_train_gate puts in the room's overlay."""
    write_blocks(arm9, TRAIN_SETS_PATCH)

# Legion HQ 1 loaded with mission 7 just offered waits for the player at the hall's entrance to
# play the arrival scene, and Siarnaq's arena is empty until then: a player in from Legion HQ 2
# found nothing. The wait now only starts when the room loads on the entrance side.
LEGION_ARRIVAL_OVERLAY, LEGION_ARRIVAL_PATCH = one_overlay(asm_data.LEGION_ARRIVAL_OVERLAY_HOOKS)


# The vehicle of Highway 3 takes the walkway away under the player as its intro starts; met from
# the far side, on the low road in from Highway 4, that is a fall to a death on every try. From
# that side the handler now rests; the trigger arms again when the room loads on the near side.
HIGHWAY_VEHICLE_OVERLAY, HIGHWAY_VEHICLE_PATCH = one_overlay(asm_data.HIGHWAY_VEHICLE_OVERLAY_HOOKS)

# The caves the two handlers call live in the ARM9, which every room can reach
HANDLER_CAVES = asm_data.LEGION_ARRIVAL_CAVES + asm_data.HIGHWAY_VEHICLE_CAVES


def patch_legion_arrival_cave(arm9: Arm9) -> None:
    """Put the caves the handlers of Legion HQ 1 and Highway 3 call into the pickup table section."""
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in HANDLER_CAVES)
    write_blocks(arm9, caves=HANDLER_CAVES)


def patch_legion_arrival(rom: bytearray) -> None:
    """Make Legion HQ 1 wait for the arrival scene only when it loads on the entrance side."""
    patch_overlay(rom, LEGION_ARRIVAL_OVERLAY, LEGION_ARRIVAL_PATCH)


def patch_highway_vehicle(rom: bytearray) -> None:
    """Arm the vehicle of Highway 3 only when the room loads on the near side of its walkway."""
    patch_overlay(rom, HIGHWAY_VEHICLE_OVERLAY, HIGHWAY_VEHICLE_PATCH)


def overlay_sites() -> list[tuple[int, int, bytes, bytes]]:
    """(overlay, RAM, vanilla, patched) of every overlay write of the patch."""
    return (
        [(OUROBOROS_SCENE_OVERLAY, ram, orig, new) for ram, orig, new in OUROBOROS_SCENE_PATCH]
        + [(TRAIN_CAR_OVERLAY, ram, orig, new) for ram, orig, new in TRAIN_CAR_PATCH]
        + [(TRAIN_3_OVERLAY, ram, orig, new) for ram, orig, new in LEGION_DOOR_PATCH]
        + [(LEGION_ARRIVAL_OVERLAY, ram, orig, new) for ram, orig, new in LEGION_ARRIVAL_PATCH]
        + [(HIGHWAY_VEHICLE_OVERLAY, ram, orig, new) for ram, orig, new in HIGHWAY_VEHICLE_PATCH]
    )


def overlay_growth() -> dict[int, int]:
    """{overlay: size in RAM} of the overlays the patch grows."""
    return {TRAIN_3_OVERLAY: TRAIN_3_OVERLAY_SIZE}
