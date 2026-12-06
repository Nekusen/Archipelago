"""RAM addresses, ROM offsets and constants of the client (Mega Man ZX Advent, USA).

Where each structure of the game lives is here; its fields are declared in layouts.py.
"""

from ..rom import AP_MAGIC, AP_MAGIC_OFFSET, AP_MARKER_SLOT_MAX, AP_MARKER_SLOT_OFF, AP_MARKER_VERSION_OFF
from ..rom.lives import DEATH_COUNT_LEN, DEATH_COUNT_RAM  # noqa: F401
from ..rom.upgrades import (
    SUB_TANK_PATCH,
    WEAPON_ENERGY_UPS_RAM,  # noqa: F401
)

DOM = "ARM9 System Bus"

# The save block and the player's persistent snapshot, each with the copy a level load restores
LIVE_BLOCK = 0x02121270  # flags the game reads and writes
CHECKPOINT_BLOCK = 0x02178F0C
PLAYER_SNAPSHOT = 0x02169DD4  # lives, E-Crystals, max HP, Life Ups, Sub Tanks
CHECKPOINT_SNAPSHOT = 0x02178FF0

# ROM header and the AP marker after it
ROM_GAME_CODE_OFF = 0x0C
ROM_GAME_CODE = b"YZXE"
ROM_AP_MAGIC_OFF = AP_MAGIC_OFFSET
ROM_AP_MAGIC = AP_MAGIC
ROM_AP_VERSION_OFF = AP_MAGIC_OFFSET + AP_MARKER_VERSION_OFF
ROM_SLOT_NAME_OFF = AP_MAGIC_OFFSET + AP_MARKER_SLOT_OFF
ROM_SLOT_NAME_LEN = AP_MARKER_SLOT_MAX

# Session: the state word every gameplay write is guarded on
SESSION_STATE = 0x02177328
STATE_INGAME = 0x500  # gameplay and cutscenes; level loads and menus use other values
STATE_DEATH = 0x900  # takes a life and reloads from the checkpoint, as any death does
STATE_LOAD_LEVEL = 0x300  # reloads the level the checkpoint record names, at the position it holds
# The state word's first two bytes: the session's mode and, in the game's mode, its phase
SESSION_MODE_GAME = 0
SESSION_MODE_GAME_OVER = 7
GAME_SETUP_PHASES = (0, 1, 2)
# The level's tile animations: 24 slots the loader fills and a respawn empties before it asks for
# the reload. Asked for by the state word alone, the reload runs one more animation tick on the
# stale slots, a DMA of negative size, and the game never comes back.
TILE_ANIM_SLOTS = 0x02112A64
TILE_ANIM_SLOTS_LEN = 96
SCENE_SCRIPT_FLAGS = 0x0210BB7E  # bit 0: a scene script (cutscene, boss intro) is running
SCENE_SCRIPT_RUNNING = 0x01

# The title plays its opening and demos as games of its own, with the same player and state word
FRONT_END_MODE = 0x0218AD98
FRONT_END_IN_GAME = 6

# Player entity
PLAYER_PTR = 0x02125F20  # points at PLAYER once a game is loaded
PLAYER = 0x02169C64
PLAYER_DEATH_STATE = bytes([0x01, 0x0A, 0x02, 0x01])  # the state a lethal hit leaves: the death animation
FREE_ACTIONS = (0x02, 0x05, 0x06)  # standing, walking, dashing: the player is in control

# What the player's persistent snapshot holds
OWNED_TANKS_MASK = 0x0F  # of the tank byte: the tanks owned
BASE_MAX_HP = 16
MAX_HP_PER_LIFE_UP = 4
MAX_LIVES = 9
MAX_E_CRYSTALS = 99999
BASE_WEAPON_ENERGY = 16
WEAPON_ENERGY_PER_UPGRADE = 4

# Save block: the flags the game reads and the copy every level load restores them from
BLOCK_LEN = 0xE4
FORM_CURRENT = 0x021212EB  # form id of the player
DNA_LIST = 0x021212EF  # forms owned, in the order the grid shows them
DNA_LIST_LEN = 14
DNA_EMPTY = 0xFF
FORM_REQUEST = 0x0217D448  # u32: writing a form id here transforms the player
FORM_REQUEST_IDLE = 0xFFFFFFFF  # no transformation pending
HUMAN_FORM_CELL = 0x021212EE  # the grid shows the human form's cell while this byte is zero
HUMAN_FORM_CELL_OFF, HUMAN_FORM_CELL_ON = 0xFF, 0
VISITED_FLAG_BASE = 135  # + level: the node shows on the map
TRANSPORT_FLAG_BASE = 574  # + level: the node can be chosen as a destination
WEAPON_ENERGY_UP_FLAG_BASE = 554  # + slot: the Biometal Upgrade lying in a level was collected
MISSION_STATE = 0x021212FE  # + mission id: one byte per story mission
# The Model A lesson of the first mission refuses the human form (flag 87) and locks two grid
# cells (89, 90) until the practice after Buckfire, which is gone; the flags are cleared as soon
# as the lesson's cutscene ends, so the mission is played as whatever form the player has
TRAIN_LESSON_FLAGS = (87, 89, 90)
# The flags that shut doors: the "scene in progress" ones of a save from before the door patch, and
# the two of the boss rush, which would shut every door of the game if a teleport carried them out
SCENE_LOCK_FLAGS = (911, 912, 903, 896)
TRAIN_BUCKFIRE_DEFEATED = 7
# From the end of the Train mission until the story repairs the train, it stays parked at the
# station and shuttles the player between its two platforms (flag 88): the car to Train 2 is out
# of reach meanwhile, so the repaired train has to leave the shuttle behind, as the story's repair does
TRAIN_PARKED_FLAG = 88
# The opening scene of the Tower of Verdure shuts the shutter behind the player (flag 100 cleared)
# until Rospark falls, and the original game offers no way out in between; quick travel, a console
# or Oil Field on foot do, and a player who comes back finds the shutter shut from outside too
TOWER_SCENE_SEEN = 2  # the Tower mission's byte once its opening scene has run
TOWER_SHUTTER_FLAG = 100
# values of the byte of the mission that is the trip to the last area
OUROBOROS_TRIP_PENDING = 2  # trip accepted: loading the hub starts it
OUROBOROS_TRIP_TAKEN = 3

# Client state, in a stretch of the save block no code, script or table of the game touches.
# Like the rest of the block it exists twice, is zeroed by a new game and travels with the save,
# so a reloaded older save grants its consumables again
CLIENT_STATE = 0x0212133C
CLIENT_STATE_MAGIC = b"APZA"
CLIENT_STATE_LEN = 0x18
MISSIONS_CLOSED = 0x02121350 # Address where we store the mission's state in the save file

MAX_UPGRADES = 4  # of each kind: Life Ups, Sub Tanks, Biometal Upgrades
# the patched instruction the client looks for, to tell a ROM patched without the code patches
ROM_PATCH_CHECK_RAM, _, ROM_PATCH_CHECK_BYTES = SUB_TANK_PATCH[0]

DEATH_ANIMATION_TICKS = 12  # how long a received death shows before the life is taken
STARTUP_TICKS = 3  # in-game ticks to wait before touching anything
RESEND_SECONDS = 2.0  # unconfirmed checks are sent again this often
INVENTORY_WAIT_SECONDS = 1.0  # after Connected, how long to wait for ReceivedItems

# On-screen notices: text left in the mailbox of rom/ui.py, shown in the game's small popup
NOTIFY_DUR = 60  # frames a finished line stays up, as the game's own pickup popups
NOTIFY_LEVELS = ("off", "progression", "useful", "all")
NOTIFY_STYLES = ("short", "full")  # one trimmed line, or pages the popup chains without closing
NOTIFY_GREEN, NOTIFY_WHITE = b"\xf1\x03", b"\xf1\x00"
NOTIFY_PAGE = b"\xfd"
NOTIFY_END = b"\xfe"
NOTIFY_QUEUE_MAX = 16

POS_KEY = "mmzxa_pos_%d"  # data storage: [level, x, y] for Universal Tracker
POS_INTERVAL = 1.0  # seconds between two positions in the same level
POS_MIN_DELTA = 48  # px of movement worth a new position
