from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld

from .constants import GAME_NAME
from .options import option_groups


class MMZXALCWebWorld(WebWorld):
    game = GAME_NAME

    theme = "ice"

    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up Mega Man ZX Advent for Archipelago.",
        "English",
        "setup_en.md",
        "setup/en",
        ["Nekusen"],
    )

    tutorials = [setup_en]  # noqa: RUF012  WebWorld declares it as a plain list attribute

    option_groups = option_groups
