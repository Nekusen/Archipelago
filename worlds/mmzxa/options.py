from dataclasses import dataclass
from typing import ClassVar

from Options import (
    Choice,
    DeathLink,
    OptionDict,
    OptionGroup,
    OptionSet,
    PerGameCommonOptions,
    Range,
    StartInventoryPool,
    Toggle,
    Visibility,
)

SECRET_DISKS = "Secret Disks"


class Character(Choice):
    """Pick your playable character: Grey or Ashe."""

    display_name = "Character"
    option_grey = 0
    option_ashe = 1
    default = 0


class Goal(Choice):
    """Goal of the seed."""

    display_name = "Goal"
    option_defeat_albert = 0
    default = 0


class GoalRequirements(OptionSet):
    """What you need before the trip to Ouroboros, the final area, is offered.

    Secret Disks: collect an amount of Secret Disks."""

    display_name = "Goal Requirements"
    valid_keys = frozenset({SECRET_DISKS})
    default = frozenset({SECRET_DISKS})


class RequiredSecretDisks(Range):
    """How many Secret Disks you need for the Secret Disks goal requirement.
    Only used with Secret Disks in Goal Requirements."""

    display_name = "Required Secret Disks"
    range_start = 1
    range_end = 82
    default = 20


class TotalSecretDisks(Range):
    """How many Secret Disks go into the pool. Only used with Secret Disks in Goal Requirements.
    It will be raised to match Required Secret Disks if its lower."""

    display_name = "Total Secret Disks"
    range_start = 1
    range_end = 82
    default = 30


class StartingForm(Choice):
    """The form you start with. Includes every playable form except the ones with no normal mobility"""

    display_name = "Starting Form"
    option_none = 0
    option_model_a = 1
    option_model_zx = 2
    option_model_h = 3
    option_model_f = 4
    option_model_l = 5
    option_model_p = 6
    option_buckfire = 7
    option_hedgeshock = 10
    option_vulturon = 11
    option_argoyle_ugoyle = 12
    option_queenbee = 13
    default = "random"


class StartWithRedCardKey(Toggle):
    """You begin with the Red Card Key instead of having to find it.
    The red card key gates a big portion of the world, so you can get stuck very early without it"""

    display_name = "Start with Red Card Key"


class CampLadder(Toggle):
    """Adds a ladder in Hunter's Camp 2, right next to the entrance to the Train Area. Without this ladder,
    almost the entire world gets gated behind any wall climb form,
    so its recommended to add this for more varied seeds"""

    display_name = "Hunter's Camp Ladder"


class SkipBossRush(Toggle):
    """Skips the boss rush of Ouroboros 2"""

    display_name = "Skip Boss Rush"


class SkipMinibosses(Choice):
    """What becomes of the mini-bosses that guard a stretch of an area. In vanilla, most of
    them come back every time you leave the area and return to it.
    - after_first_defeat: each one stays beaten once you have beaten it once.
    - always: they all count as beaten from the start, so their fights never begin.
    Logic takes this into consideration. Spidrill, in Tower of Verdure 2, is the exception and is always there,
    as you need it's attacks to reach the bottom floors."""

    display_name = "Skip Mini-Bosses"
    option_off = 0
    option_after_first_defeat = 1
    option_always = 2
    default = 0


class InfiniteLives(Toggle):
    """Infinite Lives: a death costs no life and there is no Game Over. With this on, 1-Ups
    leave the filler pool."""

    display_name = "Infinite Lives"


class Warpsanity(Toggle):
    """The Warp Points of the levels become checks: paying to activate one sends its location.
    Warping to it needs its Warp Point item that you can find in the multiworld instead."""

    display_name = "Warpsanity"
    visibility = Visibility.spoiler


class BossLogic(OptionDict):
    """Per-boss difficulty. This defines what you must be carrying before the
    logic considers you able to beat each boss and mini-boss.

    By default, Every one of them asks for any Mega Man form (Model A, ZX, H, F, L or P)
    unless you write a requirement for it here. When you do, it overrides that requirement and yours replaces that
    one. An empty requirement ("") means anything goes for that fight.

    Albert has Model A as its only requirement, since the fight is pretty much designed to use it.
    Writing a requirement for Albert here replaces Model A too.

    Keep it mind it OVERRIDES the default requirements, so in order to add extra requirements
    but keep the Mega Man Form as a requirement, add MEGAMAN to it (or "Model A" for Albert).

    It only restricts the logic: in game you can fight with whatever you
    have. What it guarantees is that the seed never forces you through a boss
    you are not equipped for by your own standard.

    Bosses: Buckfire, Chronoforce, Rospark, Atlas, Siarnaq, Queenbee, Thetis,
    Aeolus, Vulturon, Vent/Aile, Spidrill Neo, Argoyle & Ugoyle,
    Hedgeshock, Bifrost, Prometheus & Pandora, Albert.
    Mini-bosses: Langbrach, Spidrill, Desert Aspis, Capsule Converter,
    Cankerfly, Circrush, Crushpactor DD, Giganto Bole.
    The room code works as a key too ("E-4").

    Requirements: forms by name ("Model H", "Buckfire", or the short atoms A
    ZX H F L P), "Hu" (the human/reploid form), "any Mega Man" (MEGAMAN),
    "Forms x3", "Life Up x2" (or LIFEUP>=2), "Sub Tank x1" (or
    SUBTANK>=1), "Biometal Upgrade x2" (or WEUP>=2), all combined with & (and), | (or) and parentheses. A required
    upgrade is promoted from useful to progression automatically.

    Example:
      boss_logic:
        Chronoforce: "Model F | Buckfire"
        Albert: "any Mega Man & Forms x6 & Sub Tank x2 & Life Up x4"
        Buckfire: ""
    """

    display_name = "Boss Logic"
    default: ClassVar[dict[str, str]] = {}


class NotifyReceived(Choice):
    """On-screen notifications (the game's small popup) when you receive an
    item: which item classes are shown.
    off: none.
    progression: progression only.
    useful: progression and useful.
    all: progression, useful and filler ."""

    display_name = "On-screen Notifications: Received Items"
    option_off = 0
    option_progression = 1
    option_useful = 2
    option_all = 3
    default = 2


class NotifySent(Choice):
    """On-screen notifications when you send an item to another player: which classes are shown (off,
    progression, useful, all)."""

    display_name = "On-screen Notifications: Sent Items"
    option_off = 0
    option_progression = 1
    option_useful = 2
    option_all = 3
    default = 2


class NotifyStyle(Choice):
    """Format of the on-screen notification.
    short: a single line of 30 characters (the player name is dropped and the item name cuts if it does not fit).
    full: the whole text is shown regardless of how long it is (it might chain multiple popups to send all of it)."""

    display_name = "On-screen Notifications: Style"
    option_short = 0
    option_full = 1
    default = 1


OPTION_GROUPS = [
    OptionGroup("Goal", [Goal, GoalRequirements, RequiredSecretDisks, TotalSecretDisks]),
    OptionGroup("Starting Options", [Character, StartingForm, StartWithRedCardKey, CampLadder]),
    # OptionGroup("Sanities", [Warpsanity]),
    OptionGroup("Logic", [BossLogic]),
    OptionGroup("Quality of Life", [SkipBossRush, SkipMinibosses, InfiniteLives]),
    OptionGroup("Misc", [DeathLink, NotifyStyle, NotifyReceived, NotifySent]),
]


@dataclass
class MMZXAOptions(PerGameCommonOptions):
    character: Character
    goal: Goal
    goal_requirements: GoalRequirements
    required_secret_disks: RequiredSecretDisks
    total_secret_disks: TotalSecretDisks
    starting_form: StartingForm
    start_with_red_card_key: StartWithRedCardKey
    skip_boss_rush: SkipBossRush
    skip_minibosses: SkipMinibosses
    infinite_lives: InfiniteLives
    warpsanity: Warpsanity
    camp_ladder: CampLadder
    boss_logic: BossLogic
    notify_received: NotifyReceived
    notify_sent: NotifySent
    notify_style: NotifyStyle
    death_link: DeathLink
    start_inventory_from_pool: StartInventoryPool


option_groups = OPTION_GROUPS
