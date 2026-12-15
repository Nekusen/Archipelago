from __future__ import annotations

import dataclasses
import random
from collections.abc import Collection, Iterable, Mapping, Sequence
from typing import NamedTuple

from ..data.achievements import TRIBES
from ..data.addresses import NO_ID, QREC_FLAGS, QREC_HEIGHT, QREC_ID
from ..data.borgs import BORGS, COSTS, DEATH_BOMB, DEATH_ICBM, NAMES, RANDOMIZABLE
from ..data.chapters import CHAPTERS, GALACTIC_EMPEROR_CHAPTERS, TUTORIAL_CHAPTER
from ..data.packs import (
    AIR_SPAWN_HEIGHT,
    DARK_KNIGHT,
    DARK_KNIGHT_ESCORTS,
    FUSION_PAIRS,
    ISOLATED_WAVES,
    MACHINE_PACK_PAIRS,
    MACHINE_PACKS,
    PACK_DARK_KNIGHT,
    PACK_ESCORT_CELLS,
    PACK_KINDS,
    PACK_LEADER_CELLS,
    QUEUE2,
    QUEUE_RECORD,
    SPAWN_FLAGS,
    SPAWN_HEIGHTS,
    Queue,
)
from ..data.partner_forces import PARTNER_FORCES
from ..data.spawns import (
    ACE_ADDRS,
    ALT_FORMS,
    BOSS_ADDRS,
    BOSS_IDS,
    COMMANDER_FORCES,
    COMMANDER_TARGETS,
    FORCE_CELLS,
    QUEUE_CELLS,
    SCENARIO_AI_TARGETS,
    SIGNATURE_BORGS,
    SPAWN_COSTS,
    SPAWNS,
)

MODE_VANILLA = 0
MODE_BALANCED = 1
MODE_CHAOS = 2

STAT_VANILLA = 0
STAT_PROGRESSIVE = 1
STAT_RANDOM = 2

SPECIAL_VANILLA = 0
SPECIAL_SHUFFLE = 1
SPECIAL_RANDOM = 2

BOSS_VANILLA = 0
BOSS_ROSTER = 1
BOSS_FULL_RANDOM = 2

PARTNER_VANILLA = 0
PARTNER_BALANCED = 1
PARTNER_RANDOM = 2

PLANDO_LISTED = 0
PLANDO_VANILLA = 1
PLANDO_RANDOM = 2

_SALT_SHIFT = 4
_SALT_BOSS = 0xB055
_SALT_ACE = 0xACE
_SALT_ACE_REROLL = 0xACE2
_SALT_PARTNER = 0x9A27
_SALT_ESCORT = 0xE5C0
_SALT_AI = 0xA1
_SALT_LEVEL = 0x1E
_SALT_PLANDO = 0x91A0
_CELL_BITS = 32

_MAX_SPHERE = max(ch.sphere for ch in CHAPTERS.values())

_ACE_CELLS = frozenset(a for v in ACE_ADDRS.values() for a in v)
_BOSS_CELLS = frozenset(BOSS_ADDRS)
_PACK_CELLS = frozenset(PACK_LEADER_CELLS) | frozenset(a for v in PACK_ESCORT_CELLS.values() for a in v)
_SPECIAL_CELLS = _ACE_CELLS | _BOSS_CELLS | _PACK_CELLS

_LEADER_CELLS = _BOSS_CELLS | frozenset(PACK_LEADER_CELLS)

_VANILLA_ID: dict[int, int | None] = {spawn.cell: spawn.borg for rows in SPAWNS.values() for spawn in rows}
_VANILLA_CHOICES: dict[int, tuple[int, ...]] = {spawn.cell: spawn.choices for rows in SPAWNS.values() for spawn in rows}
_CELL_CHAPTER: dict[int, int] = {spawn.cell: chapter for chapter, rows in SPAWNS.items() for spawn in rows}

_CANDIDATES: tuple[int, ...] = RANDOMIZABLE

_IDS_BY_NAME = {name.casefold(): borg_id for borg_id, name in NAMES.items()}


MIN_BALANCED_COST = 10
BALANCED_COST_FACTOR = 2
AMPLIFIED_POOL_MARGIN = 150

PROGRESSIVE_NOISE = (-1, 0, 0, 0, 1)

PARTNER_BUDGET_PICK_MIN_FACTOR = 0.5
PARTNER_BUDGET_PICK_MAX_FACTOR = 1.6
PARTNER_BUDGET_EXHAUSTED_BELOW = 10

MACHINE_ESCORT_CAP = 1
MACHINE_PAIR_ESCORTS = 1
_MACHINE_INSERT_DPOS = (0.0, 0.0, 200.0)

NO_BURST_BIT = 0x40

FLAGS_OFF = QREC_FLAGS - QREC_ID
HEIGHT_OFF = QREC_HEIGHT - QREC_ID

PROTECTED_CHAPTERS = frozenset(GALACTIC_EMPEROR_CHAPTERS) | frozenset({TUTORIAL_CHAPTER})


class _StatTarget(NamedTuple):
    salt: int
    cell_field: str
    keep_mask: int


AI_TARGET = _StatTarget(_SALT_AI, "ai_cell", 0xF0)
LEVEL_TARGET = _StatTarget(_SALT_LEVEL, "level_cell", 0x00)


@dataclasses.dataclass(frozen=True)
class Escort:
    borg: int
    cap: int
    flags: int | None
    dpos: tuple[float, float, float]


class PlandoEntry(NamedTuple):
    chapters: tuple[int, ...]
    slots: tuple[int, ...] | None
    specials: bool
    borgs: tuple[int, ...]
    exclude: tuple[int, ...]
    kind: int = PLANDO_LISTED


class CellRule(NamedTuple):
    allowed: frozenset[int] | None
    excluded: frozenset[int]
    vanilla: bool = False


@dataclasses.dataclass
class EnemyPlan:
    assignments: dict[int, int | None] = dataclasses.field(default_factory=dict)
    flag_writes: dict[int, int] = dataclasses.field(default_factory=dict)
    enemy_heights: dict[int, float] = dataclasses.field(default_factory=dict)
    inserts: dict[int, tuple[Escort, ...]] = dataclasses.field(default_factory=dict)
    removes: set[int] = dataclasses.field(default_factory=set)
    packs: dict[int, int] = dataclasses.field(default_factory=dict)
    pairs: dict[int, tuple[int, int]] = dataclasses.field(default_factory=dict)


def assign_ai(seed: int, mode: int, lo: int, hi: int) -> dict[int, int]:
    return _assign_stat(seed, AI_TARGET, mode, lo, hi)


def _assign_stat(seed: int, target: _StatTarget, mode: int, low: int, high: int) -> dict[int, int]:
    if mode == STAT_VANILLA:
        return {}
    rng = _stream(seed, target.salt)
    out: dict[int, int] = {}
    for chapter in sorted(SCENARIO_AI_TARGETS):
        if chapter in PROTECTED_CHAPTERS:
            continue
        sphere = CHAPTERS[chapter].sphere
        for row in SCENARIO_AI_TARGETS[chapter]:
            out[getattr(row, target.cell_field)] = _roll_stat(rng, mode, low, high, sphere)
    for participant in COMMANDER_TARGETS:
        sphere = CHAPTERS[participant.latest_chapter].sphere
        value = _roll_stat(rng, mode, low, high, sphere)
        if target is AI_TARGET:
            out[participant.ai_cell] = (participant.vanilla_ai & target.keep_mask) | value
        else:
            out[participant.level_cell] = value
    return out


def _stream(seed: int, salt: int) -> random.Random:
    return random.Random((seed << _SALT_SHIFT) ^ salt)


def _roll_stat(rng: random.Random, mode: int, low: int, high: int, sphere: int) -> int:
    if low >= high:
        return low
    if mode == STAT_RANDOM:
        return rng.randint(low, high)
    center = low + (high - low) * sphere / _MAX_SPHERE
    value = round(center + rng.choice(PROGRESSIVE_NOISE))
    return max(low, min(high, value))


def assign_levels(seed: int, mode: int, lo: int, hi: int) -> dict[int, int]:
    return _assign_stat(seed, LEVEL_TARGET, mode, lo, hi)


def assign_partners(
    seed: int, borgs_mode: int, enemy_randomization_blacklist: Iterable[str], ace_mode: int = SPECIAL_VANILLA
) -> dict[int, int]:
    if borgs_mode == PARTNER_VANILLA and ace_mode == SPECIAL_VANILLA:
        return {}
    ace_map = _ace_permutation(seed, ace_mode, True, enemy_randomization_blacklist)
    rng = _stream(seed, _SALT_PARTNER)
    out: dict[int, int] = {}
    for commander in sorted(PARTNER_FORCES):
        final_ace = ace_map.get(commander, SIGNATURE_BORGS[commander])
        for entries in PARTNER_FORCES[commander]:
            addrs = [slot.cell for slot in entries]
            vanilla = [slot.borg for slot in entries]
            with_ace = vanilla[-1] == SIGNATURE_BORGS[commander]
            regular = vanilla[:-1] if with_ace else vanilla
            final = _partner_regulars(rng, borgs_mode, regular) + ([final_ace] if with_ace else [])
            out.update(_list_writes(addrs, vanilla, final))
    return out


def _ace_permutation(
    seed: int, ace_mode: int, partner: bool, enemy_randomization_blacklist: Iterable[str]
) -> dict[int, int]:
    rng = _stream(seed, _SALT_ACE)
    if ace_mode == SPECIAL_SHUFFLE:
        commanders = sorted(ACE_ADDRS)
        aces = [SIGNATURE_BORGS[c] for c in commanders]
        rng.shuffle(aces)
        return dict(zip(commanders, aces, strict=True))
    if ace_mode == SPECIAL_RANDOM and partner:
        return {c: rng.choice(_CANDIDATES) for c in sorted(ACE_ADDRS)}
    if ace_mode == SPECIAL_RANDOM and not partner:
        reroll_rng = _stream(seed, _SALT_ACE_REROLL)
        blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
        allowed = [candidate for candidate in _CANDIDATES if candidate not in blacklisted]
        return {c: _pick_allowed(rng, reroll_rng, blacklisted, allowed) for c in sorted(ACE_ADDRS)}
    return {c: SIGNATURE_BORGS[c] for c in SIGNATURE_BORGS}


def _pick_allowed(
    rng: random.Random, reroll_rng: random.Random, blacklisted: frozenset[int], allowed: list[int]
) -> int:
    pick = rng.choice(_CANDIDATES)
    if pick in blacklisted:
        pick = reroll_rng.choice(allowed)
    return pick


def _partner_regulars(rng: random.Random, borgs_mode: int, regular: list[int]) -> list[int]:
    if borgs_mode == PARTNER_RANDOM:
        return [rng.choice(_CANDIDATES) for _ in regular]
    if borgs_mode == PARTNER_BALANCED:
        if not regular:
            return []
        return _fill_budget(rng, sum(_spawn_cost(b) for b in regular), len(regular))
    return list(regular)


def _fill_budget(rng: random.Random, target: int, slots: int) -> list[int]:
    result: list[int] = []
    remaining = target
    for filled in range(slots):
        quota = remaining / (slots - filled)
        pool = [
            b
            for b in _CANDIDATES
            if quota * PARTNER_BUDGET_PICK_MIN_FACTOR <= COSTS[b] <= quota * PARTNER_BUDGET_PICK_MAX_FACTOR
        ]
        if pool:
            chosen = rng.choice(pool)
        else:
            chosen = min(_CANDIDATES, key=lambda b: abs(COSTS[b] - quota))
        result.append(chosen)
        remaining -= COSTS[chosen]
        if remaining < PARTNER_BUDGET_EXHAUSTED_BELOW and filled + 1 < slots:
            break
    return result


def _spawn_cost(borg_id: int) -> int:
    if borg_id in COSTS:
        return COSTS[borg_id]
    return SPAWN_COSTS.get(borg_id, 0)


def _list_writes(addrs: list[int], vanilla: list[int], final: list[int]) -> dict[int, int]:
    out: dict[int, int] = {}
    for index, addr in enumerate(addrs):
        if index < len(final):
            if final[index] != vanilla[index]:
                out[addr] = final[index]
        elif index == len(final):
            out[addr] = NO_ID
    return out


def chapter_costs(
    assignments: Mapping[int, int | None],
    inserts: Mapping[int, tuple[Escort, ...]] | None = None,
) -> dict[int, int]:
    extra = escort_costs(inserts) if inserts else {}
    costs: dict[int, int] = {}
    for chapter, spawns in SPAWNS.items():
        total = 0
        for spawn in spawns:
            final = assignments.get(spawn.cell, spawn.borg)
            if final is not None:
                total += _spawn_cost(final)
        costs[chapter] = total + extra.get(chapter, 0)
    return costs


def escort_costs(inserts: Mapping[int, tuple[Escort, ...]]) -> dict[int, int]:
    out: dict[int, int] = {}
    for cell, escorts in inserts.items():
        chapter = _CELL_CHAPTER[cell]
        out[chapter] = out.get(chapter, 0) + sum(_spawn_cost(e.borg) for e in escorts)
    return out


def pack_can_fuse(plan: EnemyPlan, cell: int) -> bool:
    return plan.packs.get(cell) in MACHINE_PACKS and not (
        plan.flag_writes.get(cell + FLAGS_OFF, SPAWN_FLAGS[cell]) & NO_BURST_BIT
    )


def plan_enemies(
    seed: int,
    mode: int,
    enemy_randomization_blacklist: Iterable[str],
    ace_mode: int = SPECIAL_VANILLA,
    boss_mode: int = SPECIAL_VANILLA,
    plando: Iterable[PlandoEntry] = (),
) -> EnemyPlan:
    plan = _randomized_plan(seed, mode, enemy_randomization_blacklist, ace_mode, boss_mode)
    if mode == MODE_VANILLA:
        return plan
    rules = plando_cell_rules(plando, cells_kept_vanilla(ace_mode, boss_mode))
    if rules:
        candidates = allowed_candidates(enemy_randomization_blacklist)
        _apply_plando(_Plando(plan, seed, mode, rules, candidates, _vanilla_pins(seed, rules), set(), set()))
    return plan


def _randomized_plan(
    seed: int, mode: int, enemy_randomization_blacklist: Iterable[str], ace_mode: int, boss_mode: int
) -> EnemyPlan:
    plan = EnemyPlan(assignments=dict(_assign_enemies(seed, mode, enemy_randomization_blacklist, ace_mode, boss_mode)))
    if mode == MODE_VANILLA:
        return plan
    rng_boss = _stream(seed, _SALT_BOSS)
    rng_escort = _stream(seed, _SALT_ESCORT)
    cells = sorted(BOSS_ADDRS) + sorted(PACK_LEADER_CELLS)
    ids = _boss_ids(rng_boss, boss_mode, cells, enemy_randomization_blacklist)
    if ids is not None:
        for cell in cells:
            plan.assignments.pop(cell, None)
        for cell, new_id in zip(cells, ids, strict=True):
            _place_boss(plan, rng_escort, enemy_randomization_blacklist, mode, cell, new_id)
    _relocate_pairs(plan)
    _place_enemy_heights(plan)
    return plan


def get_blacklisted_enemies(blacklist: Iterable[str]) -> frozenset[int]:
    blacklisted_ids: list[int] = []
    for blacklisted in blacklist:
        blacklisted_casefold = blacklisted.casefold()
        if blacklisted_casefold.startswith("_"):
            blacklisted_tribe = blacklisted_casefold[1:]
            blacklisted_ids.extend(
                [borg_id for borg_id, tribe in TRIBES.items() if tribe.casefold() == blacklisted_tribe]
            )
        else:
            blacklisted_ids.append(_IDS_BY_NAME[blacklisted_casefold])
    return frozenset(blacklisted_ids)


def _assign_enemies(
    seed: int,
    mode: int,
    enemy_randomization_blacklist: Iterable[str],
    ace_mode: int = SPECIAL_VANILLA,
    boss_mode: int = SPECIAL_VANILLA,
) -> dict[int, int]:
    out = _generic_pass(seed, mode, enemy_randomization_blacklist)
    if mode == MODE_VANILLA:
        return out
    out.update(_ace_writes(seed, ace_mode, enemy_randomization_blacklist))
    out.update(_boss_writes(seed, boss_mode, enemy_randomization_blacklist))
    return out


def _generic_pass(seed: int, mode: int, enemy_randomization_blacklist: Iterable[str]) -> dict[int, int]:
    rng = random.Random(seed)
    out: dict[int, int] = {}
    for chapter in sorted(SPAWNS):
        randomized = chapter not in PROTECTED_CHAPTERS and mode != MODE_VANILLA
        for spawn in SPAWNS[chapter]:
            if spawn.borg is None:
                out[spawn.cell] = _pinned_random_spawn(
                    rng, spawn.choices, mode, randomized, enemy_randomization_blacklist
                )
            elif randomized and _in_generic_pass(spawn.cell, spawn.borg):
                new_id = _mode_pick(rng, mode, SPAWN_COSTS.get(spawn.borg, 0), None, enemy_randomization_blacklist)
                if new_id is not None:
                    out[spawn.cell] = new_id
    return out


def _pinned_random_spawn(
    rng: random.Random,
    options: Sequence[int],
    mode: int,
    randomized: bool,
    enemy_randomization_blacklist: Iterable[str],
) -> int:
    choice = rng.choice(options)
    if not randomized:
        return choice
    new_id = _mode_pick(rng, mode, SPAWN_COSTS.get(choice, 0), None, enemy_randomization_blacklist)
    return choice if new_id is None else new_id


def _mode_pick(
    rng: random.Random, mode: int, base_cost: int, fallback: int | None, enemy_randomization_blacklist: Iterable[str]
) -> int | None:
    if mode == MODE_CHAOS:
        blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
        candidates = [candidate for candidate in _CANDIDATES if candidate not in blacklisted]
        return rng.choice(candidates) if candidates else fallback
    new_id = _balanced_pick(rng, base_cost, enemy_randomization_blacklist)
    return fallback if new_id is None else new_id


def _balanced_pick(rng: random.Random, base_cost: int, enemy_randomization_blacklist: Iterable[str]) -> int | None:
    blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
    return _balanced_among(rng, base_cost, [candidate for candidate in _CANDIDATES if candidate not in blacklisted])


def _balanced_among(rng: random.Random, base_cost: int, candidates: Sequence[int]) -> int:
    low = max(MIN_BALANCED_COST, base_cost // BALANCED_COST_FACTOR)
    high = base_cost * BALANCED_COST_FACTOR
    pool = [b for b in candidates if low <= COSTS[b] <= high]
    if len(pool) <= 1:
        closest_borg = min(candidates, key=lambda b: abs(COSTS[b] - base_cost))
        minimum_distance = abs(COSTS[closest_borg] - base_cost)
        amplified_pool = [
            b for b in candidates if abs(COSTS[b] - base_cost) <= minimum_distance + AMPLIFIED_POOL_MARGIN
        ]
        return rng.choice(amplified_pool)
    return rng.choice(pool)


def _in_generic_pass(addr: int, borg_id: int) -> bool:
    return addr not in _SPECIAL_CELLS and (borg_id in BORGS or borg_id in ALT_FORMS)


def _ace_writes(seed: int, ace_mode: int, enemy_randomization_blacklist: Iterable[str]) -> dict[int, int]:
    out: dict[int, int] = {}
    for commander, new_id in _ace_permutation(seed, ace_mode, False, enemy_randomization_blacklist).items():
        if new_id != SIGNATURE_BORGS[commander] and commander in ACE_ADDRS:
            for addr in ACE_ADDRS[commander]:
                out[addr] = new_id
    return out


def _boss_writes(seed: int, boss_mode: int, enemy_randomization_blacklist: Iterable[str]) -> dict[int, int]:
    rng_boss = _stream(seed, _SALT_BOSS)
    out: dict[int, int] = {}
    if boss_mode == BOSS_VANILLA:
        return out
    blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
    candidates = [candidate for candidate in _CANDIDATES if candidate not in blacklisted]
    pool = BOSS_IDS if boss_mode == BOSS_ROSTER else candidates
    for addr in sorted(BOSS_ADDRS):
        new_id = rng_boss.choice(pool)
        if new_id != BOSS_ADDRS[addr]:
            out[addr] = new_id
    return out


def _boss_ids(
    rng_boss: random.Random, boss_mode: int, cells: list[int], enemy_randomization_blacklist: Iterable[str]
) -> list[int] | None:
    if boss_mode == BOSS_VANILLA:
        return None
    blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
    candidates = tuple(candidate for candidate in _CANDIDATES if candidate not in blacklisted)
    allowed_packs: list[int] = []
    for pack in PACK_KINDS:
        leader, escorts = pack_escorts(pack)
        if leader in blacklisted:
            continue
        if any(escort.borg in blacklisted for escort in escorts):
            continue
        allowed_packs.append(pack)
    pack_candidates = PACK_KINDS if boss_mode == BOSS_ROSTER else tuple(allowed_packs)
    singles = BOSS_IDS if boss_mode == BOSS_ROSTER else candidates
    return [rng_boss.choice(singles + pack_candidates if cell in _PACK_ELIGIBLE else singles) for cell in cells]


def _in_queue(queue: Queue, cell: int) -> bool:
    return queue.pointer <= cell < queue.pointer + queue.records * QUEUE_RECORD


_PACK_ELIGIBLE: frozenset[int] = frozenset(PACK_LEADER_CELLS) | frozenset(
    cell for cell in BOSS_ADDRS if _in_queue(QUEUE2[_CELL_CHAPTER[cell]], cell)
)


def _place_boss(
    plan: EnemyPlan,
    rng_escort: random.Random,
    enemy_randomization_blacklist: Iterable[str],
    mode: int,
    cell: int,
    new_id: int,
) -> None:
    escort_cells = PACK_ESCORT_CELLS.get(cell, ())
    if new_id in PACK_KINDS:
        free_cells = _place_pack(plan, cell, new_id, escort_cells)
    else:
        free_cells = _place_single_boss(plan, cell, new_id, escort_cells)
    _randomize_free_escorts(plan, rng_escort, mode, free_cells, enemy_randomization_blacklist)


def _place_pack(plan: EnemyPlan, cell: int, kind: int, escort_cells: tuple[int, ...]) -> tuple[int, ...]:
    alone = kind in MACHINE_PACKS and pair_alone_at(cell)
    leader, escorts = pack_escorts(kind)
    plan.packs[cell] = kind
    _assign_cell(plan, cell, leader)
    plan.flag_writes[cell + FLAGS_OFF] = burst_flags(cell, alone)
    for escort_cell, escort in zip(escort_cells, escorts, strict=False):
        _assign_cell(plan, escort_cell, escort.borg)
        plan.flag_writes[escort_cell + FLAGS_OFF] = burst_flags(escort_cell, alone)
    leftover = escorts[len(escort_cells) :]
    if leftover:
        plan.inserts[cell] = leftover
    free_cells = escort_cells[len(escorts) :]
    if kind in MACHINE_PACKS and PACK_LEADER_CELLS.get(cell) == PACK_DARK_KNIGHT:
        for escort_cell in free_cells:
            plan.removes.add(escort_cell)
            plan.assignments[escort_cell] = None
        return ()
    return free_cells


def pair_alone_at(cell: int) -> bool:
    wave = ISOLATED_WAVES.get(_CELL_CHAPTER[cell])
    return (wave is not None and wave.leader_cell == cell) or PACK_LEADER_CELLS.get(cell) == PACK_DARK_KNIGHT


def pack_escorts(kind: int) -> tuple[int, tuple[Escort, ...]]:
    if kind == PACK_DARK_KNIGHT:
        return DARK_KNIGHT, tuple(
            Escort(escort.borg, escort.cap, None, escort.offset) for escort in DARK_KNIGHT_ESCORTS
        )
    if kind in MACHINE_PACKS:
        leader, escort = MACHINE_PACK_PAIRS[kind]
        return leader, (Escort(escort, MACHINE_ESCORT_CAP, None, _MACHINE_INSERT_DPOS),)
    raise ValueError(kind)


def _assign_cell(plan: EnemyPlan, cell: int, borg_id: int) -> None:
    if borg_id != _VANILLA_ID.get(cell):
        plan.assignments[cell] = borg_id


def burst_flags(cell: int, alone: bool) -> int:
    base = SPAWN_FLAGS[cell] & ~NO_BURST_BIT
    return base if alone else base | NO_BURST_BIT


def _place_single_boss(plan: EnemyPlan, cell: int, borg_id: int, escort_cells: tuple[int, ...]) -> tuple[int, ...]:
    _assign_cell(plan, cell, borg_id)
    if PACK_LEADER_CELLS.get(cell) in MACHINE_PACKS:
        plan.flag_writes[cell + FLAGS_OFF] = burst_flags(cell, False)
        for escort_cell in escort_cells:
            plan.flag_writes[escort_cell + FLAGS_OFF] = burst_flags(escort_cell, False)
    return escort_cells


def _randomize_free_escorts(
    plan: EnemyPlan,
    rng_escort: random.Random,
    mode: int,
    cells: tuple[int, ...],
    enemy_randomization_blacklist: Iterable[str],
) -> None:
    for escort_cell in cells:
        pick = _generic_pick(rng_escort, mode, escort_cell, enemy_randomization_blacklist)
        if pick is not None and pick != _VANILLA_ID.get(escort_cell):
            plan.assignments[escort_cell] = pick


def _generic_pick(rng: random.Random, mode: int, addr: int, enemy_randomization_blacklist: Iterable[str]) -> int | None:
    if mode == MODE_CHAOS:
        blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
        candidates = [candidate for candidate in _CANDIDATES if candidate not in blacklisted]
        return rng.choice(candidates)
    vanilla = _VANILLA_ID.get(addr)
    cost = SPAWN_COSTS.get(vanilla, 0) if vanilla is not None else 0
    return _balanced_pick(rng, cost, enemy_randomization_blacklist)


def _relocate_pairs(plan: EnemyPlan) -> None:
    for chapter in sorted(ISOLATED_WAVES):
        if chapter in PROTECTED_CHAPTERS:
            continue
        leader_cell, partner_cell = ISOLATED_WAVES[chapter]
        if leader_cell in _SPECIAL_CELLS or partner_cell in _SPECIAL_CELLS:
            continue
        cells = [spawn.cell for spawn in SPAWNS[chapter] if spawn.cell not in _SPECIAL_CELLS]
        final = {addr: plan.assignments.get(addr, _VANILLA_ID.get(addr)) for addr in cells}
        for first_id, second_id in FUSION_PAIRS:
            cells_first = [c for c in cells if final[c] == first_id]
            cells_second = [c for c in cells if final[c] == second_id]
            if not cells_first or not cells_second:
                continue
            _swap(final, leader_cell, cells_first[0])
            second_now = next(c for c in cells if final[c] == second_id)
            _swap(final, partner_cell, second_now)
            for cell in (leader_cell, partner_cell, cells_first[0], second_now):
                if final[cell] is not None:
                    plan.assignments[cell] = final[cell]
            plan.flag_writes[leader_cell + FLAGS_OFF] = burst_flags(leader_cell, True)
            plan.flag_writes[partner_cell + FLAGS_OFF] = burst_flags(partner_cell, True)
            plan.pairs[chapter] = (first_id, second_id)
            break


def _swap(final: dict[int, int | None], cell_a: int, cell_b: int) -> None:
    if cell_a != cell_b:
        final[cell_a], final[cell_b] = final[cell_b], final[cell_a]


def _place_enemy_heights(plan: EnemyPlan, skipped: Collection[int] = ()) -> None:
    for cell, borg in plan.assignments.items():
        if borg in (DEATH_ICBM, DEATH_BOMB) and cell not in skipped:
            if cell in FORCE_CELLS:
                for enemy_commander_force in COMMANDER_FORCES.values():
                    if enemy_commander_force.cells[0] == cell and enemy_commander_force.height != 0:
                        plan.enemy_heights[enemy_commander_force.height_cell] = max(
                            AIR_SPAWN_HEIGHT, enemy_commander_force.height
                        )
            elif cell in QUEUE_CELLS:
                plan.enemy_heights[cell + HEIGHT_OFF] = max(AIR_SPAWN_HEIGHT, SPAWN_HEIGHTS.get(cell, 0.0))


class _Plando(NamedTuple):
    plan: EnemyPlan
    seed: int
    mode: int
    rules: Mapping[int, CellRule]
    candidates: tuple[int, ...]
    vanilla_pins: Mapping[int, int]
    touched: set[int]
    restored: set[int]


def allowed_candidates(enemy_randomization_blacklist: Iterable[str]) -> tuple[int, ...]:
    blacklisted = get_blacklisted_enemies(enemy_randomization_blacklist)
    return tuple(candidate for candidate in _CANDIDATES if candidate not in blacklisted)


def cells_kept_vanilla(ace_mode: int, boss_mode: int) -> frozenset[int]:
    return aces_kept_vanilla(ace_mode) | bosses_kept_vanilla(boss_mode)


def aces_kept_vanilla(ace_mode: int) -> frozenset[int]:
    return _ACE_CELLS if ace_mode == SPECIAL_VANILLA else frozenset()


def bosses_kept_vanilla(boss_mode: int) -> frozenset[int]:
    return _BOSS_CELLS | _PACK_CELLS if boss_mode == BOSS_VANILLA else frozenset()


def plando_cell_rules(plando: Iterable[PlandoEntry], kept_vanilla: Collection[int] = ()) -> dict[int, CellRule]:
    rules: dict[int, CellRule] = {}
    for entry in plando:
        for _chapter, cell in plando_entry_cells(entry):
            if cell in kept_vanilla:
                continue
            rule = _stacked_rule(rules.get(cell), entry)
            if rule is None:
                rules.pop(cell, None)
            else:
                rules[cell] = rule
    return rules


def plando_entry_cells(entry: PlandoEntry) -> list[tuple[int, int]]:
    cells: list[tuple[int, int]] = []
    for chapter in entry.chapters:
        if chapter in PROTECTED_CHAPTERS:
            continue
        for slot, spawn in enumerate(SPAWNS.get(chapter, ())):
            if _entry_covers(entry, slot, spawn.cell):
                cells.append((chapter, spawn.cell))
    return cells


def _entry_covers(entry: PlandoEntry, slot: int, cell: int) -> bool:
    if entry.slots is not None:
        return slot in entry.slots
    return entry.specials or cell not in _SPECIAL_CELLS


def _stacked_rule(rule: CellRule | None, entry: PlandoEntry) -> CellRule | None:
    excluded = frozenset(entry.exclude)
    if entry.kind == PLANDO_VANILLA:
        return CellRule(None, excluded, True)
    if entry.kind == PLANDO_RANDOM:
        return CellRule(None, excluded) if excluded else None
    if entry.borgs:
        return CellRule(frozenset(entry.borgs), excluded)
    if rule is None:
        return CellRule(None, excluded)
    return rule._replace(excluded=rule.excluded | excluded)


def plando_candidates(rule: CellRule, candidates: Iterable[int]) -> list[int]:
    return _listed(rule) or [candidate for candidate in candidates if candidate not in rule.excluded]


def _listed(rule: CellRule) -> list[int]:
    return sorted(rule.allowed - rule.excluded) if rule.allowed else []


def _fits_rule(rule: CellRule, borg_id: int) -> bool:
    listed = _listed(rule)
    if listed:
        return borg_id in listed
    return ALT_FORMS.get(borg_id, borg_id) not in rule.excluded


def _vanilla_pins(seed: int, rules: Mapping[int, CellRule]) -> dict[int, int]:
    if not any(rule.vanilla for rule in rules.values()):
        return {}
    return _generic_pass(seed, MODE_VANILLA, ())


def _apply_plando(plando: _Plando) -> None:
    for cell in sorted(plando.rules):
        if cell in _LEADER_CELLS:
            _replan_leader(plando, cell)
    for cell in sorted(plando.rules):
        if cell not in _LEADER_CELLS:
            _replan_cell(plando, cell)
    replanned = plando.touched | plando.restored
    for cell in sorted(PACK_LEADER_CELLS):
        if replanned.intersection((cell, *PACK_ESCORT_CELLS.get(cell, ()))):
            _resettle_pack_home(plando, cell)
    _resettle_fusion_waves(plando, replanned)
    for cell in plando.restored & plando.plan.assignments.keys():
        if plando.plan.assignments[cell] == _VANILLA_ID.get(cell):
            del plando.plan.assignments[cell]
    plando.plan.enemy_heights.clear()
    _place_enemy_heights(plando.plan, plando.restored)


def _replan_leader(plando: _Plando, cell: int) -> None:
    plan = plando.plan
    rule = plando.rules[cell]
    pick = _plando_pick(plando, cell, _final_id(plan, cell))
    escorts_fit = not rule.vanilla and all(_fits_rule(rule, escort.borg) for escort in plan.inserts.get(cell, ()))
    if pick is not None:
        _set_cell(plando, cell, pick)
    if cell not in plando.touched and (escorts_fit or cell not in plan.inserts):
        return
    plando.touched.add(cell)
    plan.inserts.pop(cell, None)
    if cell not in PACK_LEADER_CELLS:
        plan.packs.pop(cell, None)
        plan.flag_writes.pop(cell + FLAGS_OFF, None)


def _replan_cell(plando: _Plando, cell: int) -> None:
    plan = plando.plan
    pick = _plando_pick(plando, cell, None if cell in plan.removes else _final_id(plan, cell))
    if pick is not None:
        _set_cell(plando, cell, pick)


def _plando_pick(plando: _Plando, cell: int, current: int | None) -> int | None:
    rule = plando.rules[cell]
    original = plando.vanilla_pins.get(cell, _VANILLA_ID.get(cell))
    if rule.vanilla and original is not None and _fits_rule(rule, original):
        plando.restored.add(cell)
        return original
    if not _listed(rule) and (current is None or _fits_rule(rule, current)):
        return None
    return _plando_draw(plando, cell, plando_candidates(rule, plando.candidates))


def _plando_draw(plando: _Plando, cell: int, candidates: Sequence[int]) -> int | None:
    if not candidates:
        return None
    rng = _stream((plando.seed << _CELL_BITS) | cell, _SALT_PLANDO)
    base_cost = _vanilla_cost(rng, cell)
    if plando.mode == MODE_CHAOS:
        return rng.choice(candidates)
    return _balanced_among(rng, base_cost, candidates)


def _vanilla_cost(rng: random.Random, cell: int) -> int:
    vanilla = _VANILLA_ID.get(cell)
    if vanilla is None:
        vanilla = rng.choice(_VANILLA_CHOICES[cell])
    return SPAWN_COSTS.get(vanilla, 0)


def _final_id(plan: EnemyPlan, cell: int) -> int | None:
    return plan.assignments.get(cell, _VANILLA_ID.get(cell))


def _set_cell(plando: _Plando, cell: int, borg_id: int) -> None:
    plan = plando.plan
    if cell not in plan.removes and _final_id(plan, cell) == borg_id:
        return
    plando.touched.add(cell)
    plan.removes.discard(cell)
    if borg_id == _VANILLA_ID.get(cell):
        plan.assignments.pop(cell, None)
    else:
        plan.assignments[cell] = borg_id


def _is_original(plando: _Plando, cell: int) -> bool:
    plan = plando.plan
    return cell in plando.restored or (cell not in plan.assignments and cell not in plan.removes)


def _resettle_pack_home(plando: _Plando, cell: int) -> None:
    plan = plando.plan
    escort_cells = PACK_ESCORT_CELLS.get(cell, ())
    plan.packs.pop(cell, None)
    for pack_cell in (cell, *escort_cells):
        plan.flag_writes.pop(pack_cell + FLAGS_OFF, None)
    if cell not in plan.inserts and all(_is_original(plando, pack_cell) for pack_cell in (cell, *escort_cells)):
        return
    kind = _pack_in_place(plan, cell)
    if kind is not None:
        plan.packs[cell] = kind
        alone = kind in MACHINE_PACKS and pair_alone_at(cell)
        for pack_cell in (cell, *escort_cells[: len(pack_escorts(kind)[1])]):
            plan.flag_writes[pack_cell + FLAGS_OFF] = burst_flags(pack_cell, alone)
        return
    plan.inserts.pop(cell, None)
    for escort_cell in escort_cells:
        if escort_cell in plan.removes:
            _refill_removed_escort(plando, escort_cell)
    if PACK_LEADER_CELLS[cell] in MACHINE_PACKS:
        for pack_cell in (cell, *escort_cells):
            plan.flag_writes[pack_cell + FLAGS_OFF] = burst_flags(pack_cell, False)


def _pack_in_place(plan: EnemyPlan, cell: int) -> int | None:
    escort_cells = PACK_ESCORT_CELLS.get(cell, ())
    inserted = [escort.borg for escort in plan.inserts.get(cell, ())]
    for kind in PACK_KINDS:
        leader, escorts = pack_escorts(kind)
        wanted = [escort.borg for escort in escorts]
        seated = [None if c in plan.removes else _final_id(plan, c) for c in escort_cells[: len(wanted)]]
        if _final_id(plan, cell) == leader and seated + inserted == wanted:
            return kind
    return None


def _refill_removed_escort(plando: _Plando, cell: int) -> None:
    rule = plando.rules.get(cell)
    candidates = plando.candidates if rule is None else plando_candidates(rule, plando.candidates)
    pick = _plando_draw(plando, cell, candidates)
    if pick is not None:
        _set_cell(plando, cell, pick)


def _resettle_fusion_waves(plando: _Plando, replanned: Collection[int]) -> None:
    plan = plando.plan
    for chapter, (leader_cell, partner_cell) in ISOLATED_WAVES.items():
        if leader_cell in _SPECIAL_CELLS or partner_cell in _SPECIAL_CELLS:
            continue
        if leader_cell not in replanned and partner_cell not in replanned:
            continue
        pair = (_final_id(plan, leader_cell), _final_id(plan, partner_cell))
        original = _is_original(plando, leader_cell) and _is_original(plando, partner_cell)
        fuses = not original and (pair in FUSION_PAIRS or pair[::-1] in FUSION_PAIRS)
        if fuses:
            plan.pairs[chapter] = pair
        else:
            plan.pairs.pop(chapter, None)
        for cell in (leader_cell, partner_cell):
            if fuses:
                plan.flag_writes[cell + FLAGS_OFF] = burst_flags(cell, True)
            else:
                plan.flag_writes.pop(cell + FLAGS_OFF, None)


def cell_chapter(cell: int) -> int:
    return _CELL_CHAPTER[cell]


def vanilla_id(cell: int) -> int | None:
    return _VANILLA_ID.get(cell)


def pack_members(plan: EnemyPlan, cell: int) -> list[int]:
    ids = [plan.assignments.get(cell, _VANILLA_ID.get(cell))]
    kind = plan.packs[cell]
    n_escorts = len(DARK_KNIGHT_ESCORTS) if kind == PACK_DARK_KNIGHT else MACHINE_PAIR_ESCORTS
    ids.extend(
        plan.assignments.get(escort_cell, _VANILLA_ID.get(escort_cell))
        for escort_cell in PACK_ESCORT_CELLS.get(cell, ())[:n_escorts]
    )
    ids.extend(e.borg for e in plan.inserts.get(cell, ()))
    return [i for i in ids if i is not None]


def inserted_borgs(inserts: Mapping[int, tuple[Escort, ...]]) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {}
    for cell, escorts in inserts.items():
        out.setdefault(_CELL_CHAPTER[cell], []).extend(e.borg for e in escorts)
    return out
