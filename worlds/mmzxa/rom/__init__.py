"""The .apmmzxa patch for Mega Man ZX Advent (USA): the ARM9 code patches, the pickup table,
the AP icon set and the AP marker.

One module per domain applies its patches to the ARM9 (`start`, `forms`, `upgrades`,
`cutscenes`, `table`, `pickups`, `sprites`, `warps`, `story`, `ui`, `minibosses`, `lives`), to a room overlay
(`tutorials`, `story`, `bossrush`), to a level file (`levels`) or to a text file (`ui`); `arm9`, `overlays`,
`blz` and `nds` handle the images, their compression and the ROM container.
"""

import struct

from settings import get_settings
from worlds.Files import APPatchExtension, APProcedurePatch, APTokenMixin, APTokenTypes

from . import (
    bossrush,
    cutscenes,
    doors,
    forms,
    levels,
    lives,
    minibosses,
    nds,
    pickups,
    sprites,
    start,
    story,
    table,
    travel,
    tutorials,
    ui,
    upgrades,
    warps,
)
from .arm9 import Arm9, replace_arm9

MMZXA_US_MD5 = "596462f2976c1582ff45e88aaf3fa01b"

# AP marker, written into the zero padding after the NDS header
AP_MAGIC_OFFSET = 0x1000
AP_MAGIC = b"MZXAAP\x00"
AP_MARKER_LEN = 0x80
AP_MARKER_VERSION_OFF = 0x08  # u32 major << 16 | minor << 8 | build
AP_MARKER_SLOT_OFF = 0x10
AP_MARKER_SLOT_MAX = 63  # bytes of UTF-8, then a NUL
AP_MARKER_SEED_OFF = 0x50
AP_MARKER_SEED_MAX = 31

# The player's options and the pickup table of the seed, carried inside the .apmmzxa
CFG_FILE = "mmzxa_cfg.bin"
TABLE_FILE = "pickup_table.bin"
CFG_LEN = 4
CFG_SKIP_CUTSCENES = 0x01  # byte 0, bit 0
CFG_WARPSANITY = 0x02  # byte 0, bit 1
CFG_CAMP_LADDER = 0x04  # byte 0, bit 2
CFG_SKIP_BOSS_RUSH = 0x08  # byte 0, bit 3
CFG_INFINITE_LIVES = 0x10  # byte 0, bit 4
CFG_CHARACTER_OFF = 1  # byte 1: 0 Grey, 1 Ashe
CFG_MINIBOSSES_OFF = 2  # byte 2: the skip_minibosses mode


class MMZXAPatchExtension(APPatchExtension):
    game = "Mega Man ZX Advent"

    @staticmethod
    def patch_arm9(caller: APProcedurePatch, rom: bytes, cfg_file: str, table_file: str) -> bytes:
        """Apply the code patches to the ARM9 with the options and the table of the patch file."""
        cfg = caller.get_file(cfg_file)
        return apply_patches(
            rom,
            skip_cutscenes=bool(cfg[0] & CFG_SKIP_CUTSCENES),
            character=cfg[CFG_CHARACTER_OFF],
            pickup_table=caller.get_file(table_file),
            warpsanity=bool(cfg[0] & CFG_WARPSANITY),
            camp_ladder=bool(cfg[0] & CFG_CAMP_LADDER),
            skip_boss_rush=bool(cfg[0] & CFG_SKIP_BOSS_RUSH),
            skip_minibosses=cfg[CFG_MINIBOSSES_OFF],
            infinite_lives=bool(cfg[0] & CFG_INFINITE_LIVES),
        )


def apply_code_patches(
    arm9,
    skip_cutscenes: bool = True,
    character: int = 0,
    pickup_table: bytes | None = None,
    icons: bool = True,
    warpsanity: bool = False,
    skip_minibosses: int = minibosses.MODE_OFF,
    infinite_lives: bool = False,
) -> None:
    """Every code patch, on an ARM9 image or on anything with its `write` and `add_section`.

    Without a pickup table every pickup stays vanilla, which is what a ROM built for the
    client benches needs. The icon patches need the AP set in the graphics files and the boot
    that registers it, so a bench that patches the code of a running game leaves them out.
    """
    forms.patch_form_grid(arm9)
    forms.patch_respawn_form(arm9)
    doors.patch_scene_locks(arm9)
    upgrades.patch_life_ups(arm9)
    upgrades.patch_sub_tanks(arm9)
    upgrades.patch_weapon_energy_ups(arm9)
    if skip_cutscenes:
        cutscenes.patch_skip_cutscenes(arm9)
    story.patch_lift(arm9)
    table.patch_pickup_table(arm9, pickup_table if pickup_table is not None else table.build_table({}))
    # the caves of what follows live in the table section
    start.patch_clean_start(arm9, character)
    cutscenes.patch_scene_walks(arm9)
    forms.patch_interact_any_form(arm9)
    pickups.patch_pickup_mailbox(arm9)
    pickups.patch_pickup_ap(arm9)
    pickups.patch_refill_cut(arm9)
    ui.patch_goal_line(arm9)
    ui.patch_notify(arm9)
    travel.patch_quick_travel(arm9)
    story.patch_legion_arrival_cave(arm9)
    if skip_cutscenes:
        cutscenes.patch_skip_flags(arm9)
    if icons:
        sprites.patch_icon_set(arm9)
        sprites.patch_item_icons(arm9)
        sprites.patch_icon_retry(arm9)
        sprites.patch_sprite_guard(arm9)
    if warpsanity:
        warps.patch_warp_points(arm9)
    minibosses.patch_minibosses(arm9, skip_minibosses)
    if infinite_lives:
        lives.patch_infinite_lives(arm9)


def apply_patches(
    rom: bytes,
    skip_cutscenes: bool = True,
    character: int = 0,
    pickup_table: bytes | None = None,
    warpsanity: bool = False,
    camp_ladder: bool = False,
    skip_boss_rush: bool = False,
    skip_minibosses: int = minibosses.MODE_OFF,
    infinite_lives: bool = False,
) -> bytes:
    """The ROM with every patch applied; the options default to the ones of the YAML."""
    d = bytearray(rom)
    arm9_off, _entry, arm9_ram, arm9_len = struct.unpack_from("<4I", d, nds.NDS_HDR_ARM9)
    arm9 = Arm9(bytes(d[arm9_off : arm9_off + arm9_len]), arm9_ram)
    apply_code_patches(
        arm9,
        skip_cutscenes,
        character,
        pickup_table,
        warpsanity=warpsanity,
        skip_minibosses=skip_minibosses,
        infinite_lives=infinite_lives,
    )
    # recompress into the original slot: a rebuilt ROM would shift every file after it
    replace_arm9(d, arm9_off, arm9_len, arm9.pack())
    sprites.install_icon_set(d)
    ui.install_pause_texts(d)
    tutorials.patch_atrans_tutorial(d)
    cutscenes.patch_train_scene(d)
    story.patch_ouroboros_scene(d)
    story.patch_train_gate(d)
    story.patch_legion_arrival(d)
    story.patch_highway_vehicle(d)
    bossrush.patch_boss_rush(d, skip_boss_rush)
    if camp_ladder:
        levels.patch_camp_ladder(d)
    nds.update_header_crc(d)
    return bytes(d)


def overlay_sites(skip_boss_rush: bool = False) -> list[tuple[int, int, bytes, bytes]]:
    """(overlay, RAM, vanilla, patched) of every overlay write of apply_patches."""
    return (
        tutorials.overlay_sites()
        + cutscenes.overlay_sites()
        + story.overlay_sites()
        + bossrush.overlay_sites(skip_boss_rush)
    )


def overlay_growth() -> dict[int, int]:
    """{overlay: size in RAM} of every overlay apply_patches grows before writing to it."""
    return story.overlay_growth()


class MMZXAPatch(APProcedurePatch, APTokenMixin):
    """The .apmmzxa patch: the ARM9 edits of patch_arm9, then the AP marker."""

    game = "Mega Man ZX Advent"
    hash = MMZXA_US_MD5
    patch_file_ending = ".apmmzxa"
    result_file_ending = ".nds"

    procedure = [
        ("patch_arm9", [CFG_FILE, TABLE_FILE]),
        ("apply_tokens", ["token_data.bin"]),
    ]

    @classmethod
    def get_source_data(cls) -> bytes:
        with open(get_settings().mmzxa_settings.rom_file, "rb") as f:
            return f.read()


def patch_sites(
    skip_cutscenes: bool = True,
    character: int = 0,
    warpsanity: bool = False,
    skip_minibosses: int = minibosses.MODE_OFF,
    infinite_lives: bool = False,
) -> list[tuple[int, bytes, bytes]]:
    """(RAM, vanilla, patched) of every write of apply_patches over the code of the game's ARM9."""
    return [
        *start.NEW_GAME_PATCH,
        *forms.FORM_GRID_PATCH,
        *forms.RESPAWN_FORM_PATCH,
        *doors.SCENE_LOCK_PATCH,
        *cutscenes.SCENE_WALK_PATCH,
        *story.LIFT_PATCH,
        *forms.INTERACT_PATCH,
        *upgrades.LIFE_UP_PATCH,
        *upgrades.SUB_TANK_PATCH,
        *upgrades.WEAPON_ENERGY_UPS_PATCH,
        *((*cutscenes.SKIP_CUTSCENES_PATCH, *cutscenes.SKIP_FLAGS_PATCH) if skip_cutscenes else ()),
        *pickups.PICKUP_MAILBOX_PATCH,
        *pickups.REFILL_CUT_PATCH,
        *ui.GOAL_LINE_PATCH,
        *ui.NOTIFY_PATCH,
        *travel.TRAVEL_PATCH,
        *pickups.PICKUP_AP_PATCH,
        *sprites.ICON_SET_PATCH,
        *sprites.ITEM_ICON_PATCH,
        *sprites.ICON_RETRY_PATCH,
        *sprites.SPRITE_GUARD_PATCH,
        *(warps.WARP_POINT_PATCH if warpsanity else ()),
        *minibosses.miniboss_sites(skip_minibosses),
        *(lives.INFINITE_LIVES_PATCH if infinite_lives else ()),
    ]


def pack_version(version: tuple[int, int, int]) -> int:
    """The world's (major, minor, build) as the u32 stored in the AP marker."""
    major, minor, build = version
    return major << 16 | minor << 8 | build


def unpack_version(word: int) -> tuple[int, int, int]:
    return word >> 16, (word >> 8) & 0xFF, word & 0xFF


def write_patch_config(
    patch: MMZXAPatch,
    character: int,
    warpsanity: bool = False,
    camp_ladder: bool = False,
    skip_boss_rush: bool = False,
    skip_minibosses: int = minibosses.MODE_OFF,
    infinite_lives: bool = False,
) -> None:
    """Write the options patch_arm9 reads when the player opens the patch."""
    cfg = bytearray(CFG_LEN)
    cfg[0] = (
        CFG_SKIP_CUTSCENES
        | (CFG_WARPSANITY if warpsanity else 0)
        | (CFG_CAMP_LADDER if camp_ladder else 0)
        | (CFG_SKIP_BOSS_RUSH if skip_boss_rush else 0)
        | (CFG_INFINITE_LIVES if infinite_lives else 0)
    )
    cfg[CFG_CHARACTER_OFF] = character
    cfg[CFG_MINIBOSSES_OFF] = skip_minibosses
    patch.write_file(CFG_FILE, bytes(cfg))


def write_patch_table(patch: MMZXAPatch, pickup_table: bytes) -> None:
    """Write the seed's pickup table (rom/table.py build_table) for patch_arm9 to bake."""
    patch.write_file(TABLE_FILE, pickup_table)


def write_patch_tokens(patch: MMZXAPatch, slot_name: str, seed_name: str, world_version: tuple[int, int, int]) -> None:
    """Write the AP marker: magic, world version, slot name and seed name."""
    blob = bytearray(AP_MARKER_LEN)
    blob[0 : len(AP_MAGIC)] = AP_MAGIC
    version = pack_version(world_version)
    blob[AP_MARKER_VERSION_OFF : AP_MARKER_VERSION_OFF + 4] = version.to_bytes(4, "little")
    name = slot_name.encode("utf-8")[:AP_MARKER_SLOT_MAX]
    blob[AP_MARKER_SLOT_OFF : AP_MARKER_SLOT_OFF + len(name)] = name
    seed = seed_name.encode("utf-8")[:AP_MARKER_SEED_MAX]
    blob[AP_MARKER_SEED_OFF : AP_MARKER_SEED_OFF + len(seed)] = seed
    patch.write_token(APTokenTypes.WRITE, AP_MAGIC_OFFSET, bytes(blob))
    patch.write_file("token_data.bin", patch.get_token_binary())
