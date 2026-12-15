from __future__ import annotations

import difflib
from collections.abc import Collection, Iterable, Mapping
from typing import Any, NamedTuple

from ..data.achievements import TRIBES
from ..data.borgs import NAMES, RANDOMIZABLE
from ..data.chapters import CHAPTERS
from ..data.spawns import SPAWNS
from ..data.zones import ZONES
from . import enemies
from .enemies import MODE_VANILLA, PLANDO_LISTED, PLANDO_RANDOM, PLANDO_VANILLA, PROTECTED_CHAPTERS, PlandoEntry

KEY_MISSION = "mission"
KEY_MISSIONS = "missions"
KEY_ZONE = "zone"
KEY_ZONES = "zones"
KEY_SLOTS = "slots"
KEY_BORGS = "borgs"
KEY_EXCLUDE = "exclude"
KEY_FORCE = "force"
SELECTOR_KEYS = (KEY_MISSION, KEY_MISSIONS, KEY_ZONE, KEY_ZONES)
ENTRY_KEYS = (*SELECTOR_KEYS, KEY_SLOTS, KEY_BORGS, KEY_EXCLUDE, KEY_FORCE)

ALL = "all"
REGULAR = "regular"
VANILLA = "vanilla"
RANDOM = "random"
TRIBE_PREFIX = "_"
BORG_WORDS = {VANILLA: PLANDO_VANILLA, RANDOM: PLANDO_RANDOM}

SLOT_CHAPTERS = "chapters"
SLOT_SLOTS = "slots"
SLOT_SPECIALS = "specials"
SLOT_BORGS = "borgs"
SLOT_EXCLUDE = "exclude"
SLOT_KIND = "kind"

MOST_SLOTS = max(len(spawns) for spawns in SPAWNS.values())

_BORG_BY_NAME = {name.casefold(): borg_id for borg_id, name in NAMES.items()}
_TRIBE_NAMES = sorted({tribe.casefold() for tribe in TRIBES.values()})
_TRIBE_MEMBERS = {
    name: frozenset(borg_id for borg_id, tribe in TRIBES.items() if tribe.casefold() == name) for name in _TRIBE_NAMES
}
_ZONE_BY_NAME = {name.casefold(): tile for tile, name in ZONES.items()}
_PLACEABLE = frozenset(RANDOMIZABLE)


class PlandoError(ValueError):
    pass


class Resolution(NamedTuple):
    entries: tuple[PlandoEntry, ...]
    warnings: tuple[str, ...]


class _Request(NamedTuple):
    number: int
    chapters: frozenset[int] | None
    named_chapters: frozenset[int]
    slots: tuple[int, ...] | None
    specials: bool
    borgs: frozenset[int] | None
    exclude: frozenset[int]
    force: bool | None
    kind: int


def parse_entries(raw_entries: Iterable[Any]) -> list[_Request]:
    """Checks what the player wrote in enemy_plando."""
    return [_parse_entry(number, raw) for number, raw in enumerate(raw_entries, start=1)]


def _parse_entry(number: int, raw: Any) -> _Request:
    if not isinstance(raw, Mapping):
        raise PlandoError(f"entry {number} must be a group of `key: value` lines, such as `mission: 45`")
    entry = _entry_keys(number, raw)
    if KEY_BORGS not in entry and KEY_EXCLUDE not in entry:
        raise PlandoError(f"entry {number} needs `{KEY_BORGS}` or `{KEY_EXCLUDE}`")
    chapters, named_chapters = _entry_chapters(number, entry)
    slots, specials = _entry_slots(number, entry)
    kind = _entry_kind(number, entry)
    listed = KEY_BORGS in entry and kind == PLANDO_LISTED
    return _Request(
        number=number,
        chapters=chapters,
        named_chapters=named_chapters,
        slots=slots,
        specials=specials,
        borgs=_borg_ids(number, KEY_BORGS, entry[KEY_BORGS]) & _PLACEABLE if listed else None,
        exclude=_borg_ids(number, KEY_EXCLUDE, entry[KEY_EXCLUDE]) if KEY_EXCLUDE in entry else frozenset(),
        force=_entry_force(number, entry),
        kind=kind,
    )


def _entry_kind(number: int, entry: Mapping[str, Any]) -> int:
    names = _as_list(entry.get(KEY_BORGS))
    words = [word for word in BORG_WORDS if any(_is_word(name, word) for name in names)]
    if not words:
        return PLANDO_LISTED
    if len(names) > 1:
        raise PlandoError(f"entry {number}: `{words[0]}` cannot be mixed with other names in `{KEY_BORGS}`")
    return BORG_WORDS[words[0]]


def _entry_keys(number: int, raw: Mapping[Any, Any]) -> dict[str, Any]:
    entry: dict[str, Any] = {}
    for key, value in raw.items():
        name = str(key).strip().casefold()
        if name not in ENTRY_KEYS:
            raise PlandoError(f"entry {number} has the unknown key `{key}`. Use {', '.join(ENTRY_KEYS)}")
        if name in entry:
            raise PlandoError(f"entry {number} has the key `{name}` twice")
        entry[name] = value
    return entry


def _entry_chapters(number: int, entry: Mapping[str, Any]) -> tuple[frozenset[int] | None, frozenset[int]]:
    missions = [*_as_list(entry.get(KEY_MISSION)), *_as_list(entry.get(KEY_MISSIONS))]
    zones = [*_as_list(entry.get(KEY_ZONE)), *_as_list(entry.get(KEY_ZONES))]
    named = frozenset(_mission_id(number, mission) for mission in missions if not _is_word(mission, ALL))
    tiles = {_zone_tile(number, zone) for zone in zones}
    if not any(key in entry for key in SELECTOR_KEYS) or any(_is_word(mission, ALL) for mission in missions):
        return None, named
    in_zones = {chapter for chapter, header in CHAPTERS.items() if header.tile in tiles}
    return frozenset(named & CHAPTERS.keys()) | frozenset(in_zones), named


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set, frozenset)):
        return list(value)
    return [value]


def _is_word(value: Any, word: str) -> bool:
    return isinstance(value, str) and value.strip().casefold() == word


def _mission_id(number: int, value: Any) -> int:
    mission = _whole_number(value)
    if mission is None:
        raise PlandoError(f"entry {number}: `{value}` is not a mission id")
    return mission


def _whole_number(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().removeprefix("-").isdecimal():
        return int(value.strip())
    return None


def _zone_tile(number: int, value: Any) -> int:
    name = str(value).strip().casefold()
    if name not in _ZONE_BY_NAME:
        raise PlandoError(f"entry {number}: `{value}` is not a zone. The zones are {', '.join(ZONES.values())}")
    return _ZONE_BY_NAME[name]


def _entry_slots(number: int, entry: Mapping[str, Any]) -> tuple[tuple[int, ...] | None, bool]:
    if KEY_SLOTS not in entry:
        return None, True
    values = _as_list(entry[KEY_SLOTS])
    if len(values) == 1 and _is_word(values[0], ALL):
        return None, True
    if len(values) == 1 and _is_word(values[0], REGULAR):
        return None, False
    slots: set[int] = set()
    for value in values:
        slot = _whole_number(value)
        if slot is None:
            raise PlandoError(
                f"entry {number}: `{value}` is not a slot. Use numbers such as [0, 3], or `{ALL}`, or `{REGULAR}`"
            )
        slots.add(slot)
    return tuple(sorted(slot for slot in slots if 0 <= slot < MOST_SLOTS)), True


def _borg_ids(number: int, key: str, value: Any) -> frozenset[int]:
    names = _as_list(value)
    if not names:
        raise PlandoError(f"entry {number}: `{key}` is empty")
    ids: set[int] = set()
    for name in names:
        ids |= _named_borgs(number, key, name)
    return frozenset(ids)


def _named_borgs(number: int, key: str, value: Any) -> frozenset[int]:
    name = str(value).strip().casefold()
    if name.startswith(TRIBE_PREFIX):
        tribe = name[len(TRIBE_PREFIX) :]
        if tribe not in _TRIBE_MEMBERS:
            tribes = ", ".join(TRIBE_PREFIX + known for known in _TRIBE_NAMES)
            raise PlandoError(f"entry {number}: `{value}` in `{key}` is not a tribe. The tribes are {tribes}")
        return _TRIBE_MEMBERS[tribe]
    if name not in _BORG_BY_NAME:
        close = difflib.get_close_matches(name, _BORG_BY_NAME, n=1)
        hint = f" Did you mean `{NAMES[_BORG_BY_NAME[close[0]]]}`?" if close else ""
        raise PlandoError(f"entry {number}: `{value}` in `{key}` is not a borg name.{hint}")
    return frozenset({_BORG_BY_NAME[name]})


def _entry_force(number: int, entry: Mapping[str, Any]) -> bool | None:
    if KEY_FORCE not in entry:
        return None
    if not isinstance(entry[KEY_FORCE], bool):
        raise PlandoError(f"entry {number}: `{KEY_FORCE}` must be true or false")
    return entry[KEY_FORCE]


class EnemyModes(NamedTuple):
    enemies: int
    aces: int
    bosses: int


def resolve(
    raw_entries: Iterable[Any],
    force: bool,
    blacklist: Iterable[str],
    chapters_in_seed: Iterable[int],
    modes: EnemyModes,
) -> Resolution:
    """Turns enemy_plando into the entries this seed applies, and says why any of them is left out."""
    requests = parse_entries(raw_entries)
    if modes.enemies == MODE_VANILLA:
        ignored = ("enemy_randomization is vanilla, so every entry is ignored",) if requests else ()
        return Resolution((), ignored)
    blacklisted = enemies.get_blacklisted_enemies(blacklist)
    playable = (frozenset(chapters_in_seed) & CHAPTERS.keys()) - PROTECTED_CHAPTERS
    kept_vanilla = enemies.cells_kept_vanilla(modes.aces, modes.bosses)
    entries: list[PlandoEntry] = []
    warnings: list[str] = []
    for request in requests:
        if request.named_chapters & PROTECTED_CHAPTERS:
            warnings.append(_protected_warning(request))
        chapters = playable if request.chapters is None else request.chapters & playable
        if not chapters:
            continue
        forced = force if request.force is None else request.force
        borgs, exclude, problem = _usable_borgs(request, forced, blacklisted)
        if problem:
            warnings.append(f"entry {request.number}: {problem}")
            continue
        entry = PlandoEntry(tuple(sorted(chapters)), request.slots, request.specials, borgs, exclude, request.kind)
        warnings.extend(_kept_vanilla_warnings(request.number, entry, modes))
        entries.append(entry)
    warnings.extend(_dead_end_warnings(entries, enemies.allowed_candidates(blacklist), kept_vanilla))
    return Resolution(tuple(entries), tuple(warnings))


def _kept_vanilla_warnings(number: int, entry: PlandoEntry, modes: EnemyModes) -> list[str]:
    asks_for_a_change = entry.kind == PLANDO_LISTED or bool(entry.exclude)
    if entry.slots is None or not asks_for_a_change:
        return []
    aces = enemies.aces_kept_vanilla(modes.aces)
    bosses = enemies.bosses_kept_vanilla(modes.bosses)
    named = enemies.plando_entry_cells(entry)
    warnings: list[str] = []
    for kept, what, option in ((aces, "commander aces", "commander_ace_borgs"), (bosses, "bosses", "boss_borgs")):
        missions = sorted({chapter for chapter, cell in named if cell in kept})
        if missions:
            warnings.append(
                f"entry {number}: some of its slots in mission(s) {_listed(missions)} are {what}; "
                f"{option} is vanilla, so they are left as they are"
            )
    return warnings


def _protected_warning(request: _Request) -> str:
    missions = ", ".join(str(chapter) for chapter in sorted(request.named_chapters & PROTECTED_CHAPTERS))
    return (
        f"entry {request.number}: mission(s) {missions} are never changed (the first mission and the "
        f"Galactic Emperor battle), so that part is ignored"
    )


def _usable_borgs(
    request: _Request, forced: bool, blacklisted: Collection[int]
) -> tuple[tuple[int, ...], tuple[int, ...], str]:
    if request.kind != PLANDO_LISTED or request.borgs is None:
        return (), tuple(sorted(request.exclude)), ""
    wanted = request.borgs - request.exclude
    if not request.borgs:
        return (), (), f"none of the borgs in its `{KEY_BORGS}` can be placed as an enemy, so the entry is ignored"
    if not wanted:
        return (), (), f"its `{KEY_EXCLUDE}` removes every borg in its `{KEY_BORGS}`, so the entry is ignored"
    usable = wanted if forced else wanted - frozenset(blacklisted)
    if not usable:
        return (
            (),
            (),
            (
                f"every borg in its `{KEY_BORGS}` is in enemy_randomization_blacklist, so the entry is ignored "
                f"and those enemies are randomized as usual. Add `{KEY_FORCE}: true` to the entry to use them anyway"
            ),
        )
    return tuple(sorted(usable)), (), ""


def _dead_end_warnings(
    entries: Iterable[PlandoEntry], candidates: Collection[int], kept_vanilla: Collection[int]
) -> list[str]:
    entries = tuple(entries)
    chapters: dict[int, set[int]] = {}
    for entry in entries:
        for chapter, cell in enemies.plando_entry_cells(entry):
            chapters.setdefault(cell, set()).add(chapter)
    cancelled: set[int] = set()
    empty: set[int] = set()
    for cell, rule in enemies.plando_cell_rules(entries, kept_vanilla).items():
        if not enemies.plando_candidates(rule, candidates):
            empty |= chapters[cell]
        elif rule.allowed is not None and rule.allowed <= rule.excluded:
            cancelled |= chapters[cell]
    warnings: list[str] = []
    if cancelled:
        warnings.append(
            f"mission(s) {_listed(cancelled)}: an `{KEY_EXCLUDE}` entry removes every borg that a `{KEY_BORGS}` "
            f"entry listed for some enemies; those enemies are randomized as usual"
        )
    if empty:
        warnings.append(
            f"mission(s) {_listed(empty)}: the `{KEY_EXCLUDE}` entries leave no borg to pick from for some "
            f"enemies; those enemies are left as they are"
        )
    return warnings


def _listed(chapters: Iterable[int]) -> str:
    return ", ".join(str(chapter) for chapter in sorted(chapters))


def to_slot_data(entries: Iterable[PlandoEntry]) -> list[dict[str, Any]]:
    return [
        {
            SLOT_CHAPTERS: list(entry.chapters),
            SLOT_SLOTS: None if entry.slots is None else list(entry.slots),
            SLOT_SPECIALS: entry.specials,
            SLOT_BORGS: list(entry.borgs),
            SLOT_EXCLUDE: list(entry.exclude),
            SLOT_KIND: entry.kind,
        }
        for entry in entries
    ]


def from_slot_data(raw_entries: Iterable[Mapping[str, Any]]) -> tuple[PlandoEntry, ...]:
    return tuple(
        PlandoEntry(
            chapters=tuple(int(chapter) for chapter in raw[SLOT_CHAPTERS]),
            slots=None if raw.get(SLOT_SLOTS) is None else tuple(int(slot) for slot in raw[SLOT_SLOTS]),
            specials=bool(raw.get(SLOT_SPECIALS)),
            borgs=tuple(int(borg) for borg in raw.get(SLOT_BORGS, ())),
            exclude=tuple(int(borg) for borg in raw.get(SLOT_EXCLUDE, ())),
            kind=int(raw.get(SLOT_KIND, PLANDO_LISTED)),
        )
        for raw in raw_entries
    )
