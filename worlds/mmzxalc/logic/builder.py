"""Compiles the intermediate representation of the logic document into Rule Builder rules, and the
records the generated logic module is written with."""

import dataclasses
from typing import NamedTuple

from rule_builder.field_resolvers import FromOption
from rule_builder.options import OptionFilter
from rule_builder.rules import And, CanReachRegion, False_, Has, HasAny, HasFromList, HasFromListUnique, Or, Rule, True_

from .. import options as O
from . import bosses as B
from . import document as F


class Edge(NamedTuple):
    """An entrance of the generated module: from one region to another, under a rule."""

    src: str
    dst: str
    rule: Rule


class Spot(NamedTuple):
    """A location or event of the generated module: its region and its rule."""

    region: str
    rule: Rule


def option_filter(option: str, value, operator: str = "eq") -> OptionFilter:
    """An option filter by the class name of the option, as the document names it."""
    return OptionFilter(getattr(O, option), value, operator)


def boss_requirements(world) -> dict:
    """{boss id: REQ} from the boss_logic option, cached on the world for the other hooks."""
    reqs = getattr(world, "_mmzxalc_boss_reqs", None)
    if reqs is None:
        reqs = B.parse_boss_logic(world.options.boss_logic.value)
        world._mmzxalc_boss_reqs = reqs
    return reqs


def fight_skipped(world, boss_id: str) -> bool:
    """Whether the slot's options take the fight out of the game: a mini-boss skipped from the start."""
    return boss_id in F.SKIPPED_MINIBOSSES and world.options.skip_minibosses.value == O.SkipMinibosses.option_always


def fight_requirement(world, boss_id: str) -> dict:
    """What the logic asks for one fight: the YAML's requirement in place of the fight's default
    (any Mega Man; Model A for Albert), and nothing for a fight that never starts."""
    if fight_skipped(world, boss_id):
        return F.req_free()
    return boss_requirements(world).get(boss_id, F.default_boss_req(boss_id))


@dataclasses.dataclass()
class BossRequirement(Rule, game=F.GAME):
    """What one boss or mini-boss asks for in this slot: see fight_requirement."""

    boss_id: str

    def _instantiate(self, world) -> Rule.Resolved:
        req = fight_requirement(world, self.boss_id)
        if F.req_is_free(req):
            return True_().resolve(world)
        child = compile_ir(F.req_ir(req, F.TIER)).resolve(world)
        return self.Resolved(
            child,
            F.FIGHTS[self.boss_id]["name"],
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    def __str__(self) -> str:
        return "BossRequirement(%s)" % self.boss_id

    class Resolved(Rule.Resolved):
        child: Rule.Resolved
        boss_name: str

        def __post_init__(self) -> None:
            object.__setattr__(self, "force_recalculate", self.force_recalculate or self.child.force_recalculate)
            super().__post_init__()

        def _evaluate(self, state) -> bool:
            return self.child(state)

        def item_dependencies(self) -> dict:
            return {name: {id(self), *rules} for name, rules in self.child.item_dependencies().items()}

        def region_dependencies(self) -> dict:
            return {name: {id(self), *rules} for name, rules in self.child.region_dependencies().items()}

        def location_dependencies(self) -> dict:
            return {name: {id(self), *rules} for name, rules in self.child.location_dependencies().items()}

        def entrance_dependencies(self) -> dict:
            return {name: {id(self), *rules} for name, rules in self.child.entrance_dependencies().items()}

        def explain_json(self, state=None) -> list:
            return [{"type": "text", "text": "Beat %s with " % self.boss_name}, *self.child.explain_json(state)]

        def explain_str(self, state=None) -> str:
            return "Beat %s with %s" % (self.boss_name, self.child.explain_str(state))

        def __str__(self) -> str:
            return "Beat %s with %s" % (self.boss_name, self.child)


GOAL = Has(
    F.DISK_ITEM,
    count=FromOption(O.RequiredSecretDisks),
    options=[OptionFilter(O.GoalRequirements, F.GOAL_KEY, "contains")],
    filtered_resolution=True,
)


def compile_ir(ir, gates=None) -> Rule:
    """The Rule of an IR node; `gates` is the table of the document's story gates it may name."""
    kind = ir[0]
    if kind == "true":
        return True_()
    if kind == "false":
        return False_()
    if kind == "and":
        return And(*(compile_ir(c, gates) for c in ir[1]))
    if kind == "or":
        return Or(*(compile_ir(c, gates) for c in ir[1]))
    if kind == "has":
        return Has(ir[1], ir[2])
    if kind == "has_if":
        return Has(ir[1], options=[option_filter(ir[2], ir[3])])
    if kind == "has_any":
        return HasAny(*ir[1])
    if kind == "has_from_list":
        return HasFromList(*ir[1], count=ir[2])
    if kind == "has_from_list_unique":
        return HasFromListUnique(*ir[1], count=ir[2])
    if kind == "reach":
        return CanReachRegion(ir[1])
    if kind == "option_true":
        return True_(options=[option_filter(ir[1], ir[2])])
    if kind == "goal":
        return GOAL
    if kind == "boss":
        return BossRequirement(ir[1])
    if kind == "gate":
        return compile_ir(gates[ir[1]], gates)
    if kind == "macro":
        return compile_ir(F.MACRO_IR[ir[1]], gates)
    raise ValueError("unknown IR node %r" % (ir,))


def compile_req(req, tier=F.TIER) -> Rule:
    """The Rule of a requirement that names no story gate, such as a boss requirement."""
    return compile_ir(F.req_ir(req, tier))
