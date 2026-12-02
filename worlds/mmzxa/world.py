import os
from typing import Any, ClassVar, TextIO

import settings
from Options import Option, OptionError
from typing_extensions import override
from worlds.AutoWorld import World

from . import items, locations, regions, rom, tracker, web_world
from . import options as mmzxa_options
from .constants import GAME_NAME
from .data.items import FILLERS
from .data.model import EXTRA_LIFE
from .items import ITEM_GROUPS, ITEM_NAME_TO_ID
from .locations import LOCATION_GROUPS, LOCATION_NAME_TO_ID
from .logic import bosses, document
from .logic.builder import BossRequirement
from .rom import MMZXAPatch, table
from .rom.table import PICKUP_SLOTS

FILLER_WEIGHTS = {name: item.weight for name, item in FILLERS.items()}
FILLER_WEIGHTS_INFINITE_LIVES = {name: item.weight for name, item in FILLERS.items() if item.effect != EXTRA_LIFE}

SLOT_DATA_OPTIONS = (
    "character",
    "goal",
    "goal_requirements",
    "required_secret_disks",
    "total_secret_disks",
    "starting_form",
    "start_with_red_card_key",
    "skip_boss_rush",
    "skip_minibosses",
    "warpsanity",
    "camp_ladder",
    "boss_logic",
    "death_link",
)


class MMZXASettings(settings.Group):
    class RomFile(settings.UserFilePath):
        """Path to the Mega Man ZX Advent (USA) ROM."""

        description = "Mega Man ZX Advent (USA) ROM File"
        copy_to = "mmzxa_us.nds"
        md5s: ClassVar[list[str | bytes]] = [rom.MMZXA_US_MD5]

    rom_file: RomFile = RomFile(RomFile.copy_to)

    class UTPackPath(settings.FilePath):
        """Path to the Mega Man ZX Advent tracker pack: Universal
        Tracker loads the map images from it. Leave it empty and UT will ask
        for the file the first time it needs it."""

        description = "Mega Man ZX Advent Tracker Pack (zip)"
        required = False
        ut_dialog_name = "Select the Mega Man ZX Advent tracker pack"

    ut_pack_path: UTPackPath | str = UTPackPath()


class MMZXAWorld(World):
    """Mega Man ZX Advent is a 2007 Nintendo DS action platformer by Inti Creates and
    Capcom. Copy the forms of the bosses you defeat, explore the areas
    around Hunter's Camp, collect Secret Disks and upgrades, complete missions and
    defeat Albert."""

    game = GAME_NAME
    web = web_world.MMZXAWebWorld()

    options_dataclass = mmzxa_options.MMZXAOptions
    options: mmzxa_options.MMZXAOptions  # pyright: ignore[reportIncompatibleVariableOverride]

    settings_key = "mmzxa_settings"
    settings: ClassVar[MMZXASettings]  # pyright: ignore[reportIncompatibleVariableOverride]

    location_name_to_id = LOCATION_NAME_TO_ID
    item_name_to_id = ITEM_NAME_TO_ID
    item_name_groups = ITEM_GROUPS
    location_name_groups = LOCATION_GROUPS

    boss_requirements: dict[str, dict]
    boss_progression_items: frozenset[str] = frozenset()

    tracker_world: ClassVar[dict[str, Any]] = {
        "map_page_folder": "tracker",
        "external_pack_key": "ut_pack_path",
        "map_page_maps": "maps.json",
        "map_page_locations": "locations.json",
        "map_page_setting_key": "mmzxa_pos_{player}",
        "map_page_index": tracker.map_page_index,
        "location_setting_key": "mmzxa_pos_{player}",
        "location_icon_coords": tracker.location_icon_coords,
    }

    ut_can_gen_without_yaml = True

    @override
    def generate_early(self) -> None:
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        if re_gen_passthrough and self.game in re_gen_passthrough:
            slot_data: dict[str, Any] = re_gen_passthrough[self.game]
            slot_options: dict[str, Any] = slot_data.get("options", {})
            for key, value in slot_options.items():
                opt: Option | None = getattr(self.options, key, None)
                if opt is not None:
                    setattr(self.options, key, opt.from_any(value))
        try:
            self.boss_requirements = bosses.parse_boss_logic(self.options.boss_logic.value)
        except ValueError as e:
            raise OptionError(f"[{self.player_name}] boss_logic: {e}") from e
        if self.options.total_secret_disks < self.options.required_secret_disks:
            raise OptionError(f"[{self.player_name}] total_secret_disks can't be lower than required_secret_disks")
        if not self.options.goal_requirements.value:
            raise OptionError(f"[{self.player_name}] goal_requirements can't be empty")
        self.boss_progression_items = frozenset(bosses.items_used(self.boss_requirements))

    @override
    def create_regions(self) -> None:
        world_regions = regions.create_regions(self)
        locations.create_all_locations(self, world_regions)

    @override
    def create_items(self) -> None:
        items.create_items(self)

    @override
    def create_item(self, name: str) -> items.MMZXAItem:
        return items.create_item_with_correct_classification(self, name)

    @override
    def get_filler_item_name(self) -> str:
        weights = FILLER_WEIGHTS_INFINITE_LIVES if self.options.infinite_lives else FILLER_WEIGHTS
        return self.random.choices(list(weights.keys()), list(weights.values()))[0]

    @override
    def fill_slot_data(self) -> dict[str, Any]:
        required_disks, total_disks = items.disk_counts(self.options)
        return {
            "version": self.world_version.as_simple_string(),
            "character": self.options.character.value,
            "death_link": bool(self.options.death_link.value),
            "warpsanity": bool(self.options.warpsanity.value),
            "infinite_lives": bool(self.options.infinite_lives.value),
            "camp_ladder": bool(self.options.camp_ladder.value),
            "skip_boss_rush": bool(self.options.skip_boss_rush.value),
            "skip_minibosses": self.options.skip_minibosses.value,
            "goal_requirements": {
                "secret_disks": {
                    "required_secret_disks": required_disks,
                    "total_secret_disks": total_disks,
                }
            },
            "human_item": items.HUMAN_ITEM_BY_CHARACTER[self.options.character.value],
            "notify_received": self.options.notify_received.current_key,
            "notify_sent": self.options.notify_sent.current_key,
            "notify_style": self.options.notify_style.current_key,
            # --- Universal Tracker ---
            "options": self.options.as_dict(*SLOT_DATA_OPTIONS),
        }

    @override
    def pre_fill(self) -> None:
        """Fails early when boss_logic makes the goal unreachable even with the whole pool."""
        requirements = self.boss_requirements
        if not requirements:
            return
        state = self.multiworld.get_all_state()
        if self.multiworld.completion_condition[self.player](state):
            return
        blocked = []
        for boss in sorted(requirements):
            rule = BossRequirement(boss)
            resolved = rule.resolve(self)
            if not resolved(state):
                blocked.append(document.FIGHTS[boss]["name"])
        boss_names = ", ".join(blocked) or "none (check the rest of the logic)"
        raise OptionError(
            f"[{self.player_name}] boss_logic: the seed cannot be completed even with every item. "
            f"Bosses whose requirement is still unmet: {boss_names}."
        )

    @override
    def generate_output(self, output_directory: str) -> None:
        patch = MMZXAPatch(player=self.player, player_name=self.player_name)
        rom.write_patch_config(
            patch,
            self.options.character.value,
            bool(self.options.warpsanity.value),
            bool(self.options.camp_ladder.value),
            bool(self.options.skip_boss_rush.value),
            self.options.skip_minibosses.value,
            bool(self.options.infinite_lives.value),
        )
        rom.write_patch_table(patch, table.build_table(self._get_pickup_icons()))
        rom.write_patch_tokens(patch, self.player_name, self.multiworld.seed_name, self.world_version)
        out_name = self.multiworld.get_out_file_name_base(self.player)
        patch.write(os.path.join(output_directory, out_name + patch.patch_file_ending))

    def _get_pickup_icons(self) -> dict[str, int]:
        return {
            location.name: table.icon_code(
                location.item.name, location.item.player == self.player, location.item.advancement, location.item.useful
            )
            for location in self.multiworld.get_locations(self.player)
            if location.name in PICKUP_SLOTS and location.item is not None
        }

    @override
    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        human_form = items.HUMAN_ITEM_BY_CHARACTER[self.options.character.value]
        starting_form_id = self.options.starting_form
        starting_form_name = human_form if starting_form_id == 0 else items.FORM_ITEM_NAMES[starting_form_id]
        spoiler_handle.write(f"Starting form: {starting_form_name}\n")
        spoiler_handle.write(f"Goal requirements: {self.options.goal_requirements}\n")
        requirements = bosses.describe(self.boss_requirements)
        spoiler_handle.write(f"Boss logic: {requirements}\n")

    @staticmethod
    def interpret_slot_data(slot_data: dict) -> dict:
        return slot_data
