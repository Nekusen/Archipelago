"""Per-boss requirements from the player's boss_logic option.

A logic-only restriction: the seed never routes the player through a boss they are not
equipped for by their own standard. A boss or mini-boss the YAML names asks for what the
YAML says and nothing else; the rest ask for their default: any Mega Man, Model A for Albert.
The YAML uses the same syntax as the logic editor.
"""

import re

from . import document as F


def _norm(s) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s).lower())


# YAML keys: boss name, id, room code or room label, compared without case, spaces or punctuation.
BOSS_BY_KEY = {}
for _bid, _v in F.FIGHTS.items():
    for _alias in (_bid, _v["name"], _v["room"], F.room_label(_v["room"])):
        assert BOSS_BY_KEY.setdefault(_norm(_alias), _bid) == _bid, _alias
BOSS_NAMES = [v["name"] for v in F.FIGHTS.values()]

# Plain-language aliases rewritten to atoms before parsing; the longest form names go first.
_FORM_BY_NAME = sorted(((item, atom) for atom, item in F.FORM_ITEM.items()), key=lambda kv: -len(kv[0]))
_SUBS = [
    (r"\bany\s+form\b", lambda m: "FORM"),
    (r"\bany\s+mega\s*man\b", lambda m: "MEGAMAN"),
    (r"\bany\s+mobile\s+form\b", lambda m: "MOBILE"),
    (r"\bany\s+climbing\s+form\b", lambda m: "CLIMB"),
    (r"\bany\s+block\s+breaker\b", lambda m: "BREAKER"),
    (r"\bany\s+stairs\s+form\b", lambda m: "STAIRS"),
    (r"\bforms?\s*(?:x\s*)?(\d+)", lambda m: "FORMS>=" + m.group(1)),
    (r"\blife\s*ups?\s*(?:x\s*)?(\d+)", lambda m: "LIFEUP>=" + m.group(1)),
    (r"\bsub\s*tanks?\s*(?:x\s*)?(\d+)", lambda m: "SUBTANK>=" + m.group(1)),
    (r"\bweapon\s*energy\s*ups?\s*(?:x\s*)?(\d+)", lambda m: "WEUP>=" + m.group(1)),
    (r"\bbiometal\s*upgrades?\s*(?:x\s*)?(\d+)", lambda m: "WEUP>=" + m.group(1)),
    (r"\b(?:model\s+)?(?:hu|re)\b|\bhuman\s*form\b", lambda m: F.HUMAN_ATOM),
] + [(r"\b%s\b" % re.escape(item).replace(r"\ ", r"\s+"), lambda m, _a=atom: _a) for item, atom in _FORM_BY_NAME]

# A boss requirement may not name another boss, a mission or a story gate: those depend on
# regions this very requirement may be closing off.
_FORBIDDEN = set(F.BOSS_ATOMS) | set(F.MISSION_EVENT) | set(F.DEFEATED_EVENT)


def friendly_to_dsl(expr: str) -> str:
    """Rewrites the plain-language aliases of a YAML requirement to atoms."""
    out = str(expr)
    for pat, rep in _SUBS:
        out = re.sub(pat, rep, out, flags=re.IGNORECASE)
    return out


def resolve_boss(key: str) -> str:
    """Boss id of a YAML key; ValueError if it is unknown."""
    bid = BOSS_BY_KEY.get(_norm(key))
    if bid is None:
        raise ValueError("unknown boss %r. Valid names: %s" % (key, ", ".join(BOSS_NAMES)))
    return bid


def parse_boss_logic(value) -> dict:
    """{boss id: REQ} from the option value; an empty entry is a requirement too: anything goes."""
    out, seen = {}, {}
    for key, expr in dict(value or {}).items():
        bid = resolve_boss(key)
        if bid in seen:
            raise ValueError(
                "boss %s appears twice in boss_logic (%r and %r)" % (F.FIGHTS[bid]["name"], seen[bid], key)
            )
        seen[bid] = key
        if expr is None:
            expr = ""
        if isinstance(expr, (list, tuple)):  # list = AND of requirements
            expr = " & ".join(str(x) for x in expr)
        try:
            dnf = F.parse_expr(friendly_to_dsl(str(expr)))
        except ValueError as e:
            raise ValueError("boss_logic[%s]: %s" % (key, e)) from None
        req = {"normal": dnf}
        atoms = F.req_atoms(req)
        bad = sorted(a for a in atoms if a in _FORBIDDEN) + sorted("GATE_%d" % g for g in F.gate_atoms(atoms))
        if bad:
            raise ValueError("boss_logic[%s]: %s cannot be required (only items can)" % (key, ", ".join(bad)))
        out[bid] = req
    return out


def items_used(reqs) -> set:
    """Useful items that these requirements turn into progression."""
    atoms = set()
    for req in (reqs or {}).values():
        atoms |= F.req_atoms(req)
    return F.progression_items(atoms)


def describe(reqs) -> dict:
    """{boss name: requirement text} of the bosses the YAML names, for the slot data."""
    return {
        F.FIGHTS[b]["name"]: F.dnf_to_text(F.req_alternatives(r, "expert")) for b, r in sorted((reqs or {}).items())
    }


def unanchored(anchored, reqs) -> list:
    """Names of the bosses that have a requirement but are not among the `anchored` boss ids."""
    return [F.FIGHTS[b]["name"] for b in sorted(reqs or {}) if b not in set(anchored)]
