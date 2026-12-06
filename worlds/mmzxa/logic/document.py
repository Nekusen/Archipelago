"""Shared core of the logic document: atoms, requirements, regions, validation, the intermediate
representation of the rules and the exporters of the generated files.

Imports nothing from Archipelago, so the editor and the tools load it on their own.
"""

import json
import re

FORMAT_VERSION = 1
TIERS = ["normal", "expert"]
# Names of the regions every world has besides the document's: the origin and the holder of the
# locations that stand for more than one region
MENU, FIELD = "Menu", "Field"

# Atoms

# The fourteen forms, in the order of the game's transformation grid.
FORM_ITEM = {
    "A": "Model A",
    "ZX": "Model ZX",
    "H": "Model H",
    "F": "Model F",
    "L": "Model L",
    "P": "Model P",
    "BUCKFIRE": "Buckfire",
    "CHRONOFORCE": "Chronoforce",
    "ROSPARK": "Rospark",
    "HEDGESHOCK": "Hedgeshock",
    "VULTURON": "Vulturon",
    "ARGOYLE": "Argoyle & Ugoyle",
    "QUEENBEE": "Queenbee",
    "BIFROST": "Bifrost",
}
MEGA_MEN = ["A", "ZX", "H", "F", "L", "P"]
# Forms that get around on their own (the human one too): Chronoforce cannot move out of water,
# Bifrost cannot open doors and Rospark crawls and cannot jump. And the forms that climb walls.
MOBILE_FORMS = MEGA_MEN + ["BUCKFIRE", "HEDGESHOCK", "VULTURON", "ARGOYLE", "QUEENBEE"]
CLIMB_FORMS = MEGA_MEN + ["BUCKFIRE", "VULTURON", "QUEENBEE"]
# The forms that break blocks, and the ones that climb stairs (the human one too)
BREAKER_FORMS = ["F", "BUCKFIRE", "VULTURON", "ARGOYLE", "BIFROST"]
STAIRS_FORMS = MEGA_MEN + ["ARGOYLE", "HEDGESHOCK"]
# The story keys, items like the forms; the repaired train is one of them. The Transerver
# destinations need no atom: a warp edge asks for the item that opens its destination on its own.
KEY_ITEM = {
    "RED_CARD_KEY": "Red Card Key",
    "GREEN_CARD_KEY": "Green Card Key",
    "INIT_KEY": "Init. Key",
    "TRAIN_REPAIR": "Train Repair",
}
# The chips of the Item menu: useful items, so a rule that asks for one makes it progression
CHIP_ITEM = {
    "ABSORBER": "Absorber",
    "ERASER": "Eraser",
    "FEATHERWEIGHT": "Featherweight",
    "EXTENDER": "Extender",
    "ICE_BOOTS": "Ice Boots",
    "WIND_BOOTS": "Wind Boots",
    "FROG": "Frog",
    "WARRIOR_HELMET": "Warrior Helmet",
    "SOCCER_BALL": "Soccer Ball",
    "MAGIC_PUMPKIN": "Magic Pumpkin",
    "DEMON_BUSTER": "Demon Buster",
    "BABY_DOLL": "Baby Doll",
}
ATOM_ITEM = {**FORM_ITEM, **KEY_ITEM, **CHIP_ITEM}
# The goal requirement of the player's YAML: so many Secret Disk items
GOAL_ATOM = "GOAL"
DISK_ITEM = "Secret Disk"
GOAL_KEY = "Secret Disks"
# The human form, an item of the character of the YAML (Grey's Re, Ashe's Hu); the character
# itself: one of the two is always true
HUMAN_ATOM = "HU"
HUMAN_ITEM = {0: "Model Re", 1: "Model Hu"}
CHARACTER_ATOMS = ("GREY", "ASHE")
# YAML options the world answers as atoms: the ladder of Hunter's Camp 2
LADDER_ATOM = "CAMP_LADDER"
OPTION_ATOMS = (LADDER_ATOM,)
HOST_ATOMS = (GOAL_ATOM, HUMAN_ATOM) + CHARACTER_ATOMS + OPTION_ATOMS
# The option classes of the world's options.py the rules filter on, and where the serialized
# rules find them
CHARACTER_OPTION, LADDER_OPTION, WARPSANITY_OPTION, RUSH_OPTION = (
    "Character",
    "CampLadder",
    "Warpsanity",
    "SkipBossRush",
)
GOAL_OPTION, DISKS_OPTION = "GoalRequirements", "RequiredSecretDisks"
OPTIONS_MODULE = "worlds.mmzxa.options"

MISSION_EVENT = {
    "TRANSPORT_CONTAINER": "Cleared: Transport Container",
    "CRASH_SITE_ICE_FLOE": "Cleared: Crash Site (Ice Floe)",
    "CRASH_SITE_TOWER": "Cleared: Crash Site (Tower)",
    "CRASH_SITE_OIL_FIELD": "Cleared: Crash Site (Oil Field)",
    "DELIVER_THE_BIOMETAL": "Cleared: Deliver the Biometal",
    "MODEL_W_CENTER": "Cleared: Model W (Center)",
    "MODEL_W_HIGHWAY": "Cleared: Model W (Highway)",
    "MODEL_W_F_RUINS": "Cleared: Model W (F.Ruins)",
    "MODEL_W_SCRAPYARD": "Cleared: Model W (Scrapyard)",
    "RETRIEVE_MODEL_W": "Cleared: Retrieve Model W",
    "GET_ALBERT_WATERFALL": "Cleared: Get Albert (Waterfall)",
    "GET_ALBERT_LAB": "Cleared: Get Albert (Lab)",
    "GET_ALBERT_BIO_LAB": "Cleared: Get Albert (Bio Lab)",
    "TO_ALBERTS_HIDEOUT": "Cleared: To Albert's Hideout",
}
MISSION_PREFIX, CLEARED_PREFIX = "Mission - ", "Cleared: "
# Count atoms NAME>=n: (item or events, copies that exist). Any n >= 1 parses.
COUNT_ATOMS = {"LIFEUP": ("Life Up", 4), "SUBTANK": ("Sub Tank", 4), "WEUP": ("Biometal Upgrade", 4)}
LIST_COUNT_ATOMS = {
    "MISSIONS": (list(MISSION_EVENT.values()), len(MISSION_EVENT)),
    "FORMS": (list(FORM_ITEM.values()), len(FORM_ITEM)),
}
# Any-of macros: atom -> (the form atoms it stands for, whether the human form counts too)
MACRO_FORMS = {
    "FORM": (None, False),
    "MEGAMAN": (MEGA_MEN, False),
    "MOBILE": (MOBILE_FORMS, True),
    "CLIMB": (CLIMB_FORMS, False),
    "BREAKER": (BREAKER_FORMS, False),
    "STAIRS": (STAIRS_FORMS, True),
}
MACRO_ATOMS = tuple(MACRO_FORMS)
CONST_TRUE = ("TRUE", "ANY", "FREE")
CONST_FALSE = ("FALSE", "NEVER", "IMPOSSIBLE")

_COUNT_RE = re.compile(r"^([A-Z_]+)>=(\d+)$")
_GATE_RE = re.compile(r"^GATE_(\d+)$")
# REACH(room/region): being able to get to that region of the document, wherever the rule sits;
# a sub-room shared by several paths (break every generator, then the door opens) is written once
_REACH_RE = re.compile(r"^REACH\(([A-Za-z][0-9]{2})(?:/([A-Za-z0-9_-]+))?\)$", re.IGNORECASE)

# Boss anchoring

# The document only anchors a fight: a `boss` tag on its arena region, or a BOSS_<ID> atom where
# there is no such region. The fight asks for its default (any Mega Man; Model A for Albert, its
# own `req`), or for what the player's boss_logic says in its place. DEFEATED_<ID> is the event of
# having beaten the boss, for what it opens.
BOSSES = {
    "buckfire": {"name": "Buckfire", "room": "c02"},
    "chronoforce": {"name": "Chronoforce", "room": "e04"},
    "rospark": {"name": "Rospark", "room": "f04"},
    "atlas": {"name": "Atlas", "room": "g04"},
    "siarnaq": {"name": "Siarnaq", "room": "h01"},
    "queenbee": {"name": "Queenbee", "room": "i04"},
    "thetis": {"name": "Thetis", "room": "j04"},
    "aeolus": {"name": "Aeolus", "room": "k04"},
    "vulturon": {"name": "Vulturon", "room": "l04"},
    "vent_aile": {"name": "Vent/Aile", "room": "m02"},
    "spidrill_neo": {"name": "Spidrill Neo", "room": "m04"},
    "argoyle": {"name": "Argoyle & Ugoyle", "room": "n01"},
    "hedgeshock": {"name": "Hedgeshock", "room": "a04"},
    "bifrost": {"name": "Bifrost", "room": "o03"},
    "prometheus_pandora": {"name": "Prometheus & Pandora", "room": "p04"},
    "albert": {"name": "Albert", "room": "q04", "req": {"normal": [["A"]]}},
}
# The mini-bosses that guard a stretch of a room: no locations, no events, only a fight in the
# way. The skip_minibosses option takes them out, all but the one that `stays`: Spidrill's
# attacks break the floors down to the rooms below it, so it is there on every visit.
MINIBOSSES = {
    "langbrach": {"name": "Langbrach", "room": "e02"},
    "spidrill": {"name": "Spidrill", "room": "f02", "stays": True},
    "desert_aspis": {"name": "Desert Aspis", "room": "g02"},
    "capsule_converter": {"name": "Capsule Converter", "room": "i02"},
    "cankerfly": {"name": "Cankerfly", "room": "j02"},
    "circrush": {"name": "Circrush", "room": "j03"},
    "crushpactor_dd": {"name": "Crushpactor DD", "room": "m03"},
    "giganto_bole": {"name": "Giganto Bole", "room": "n04"},
}
SKIPPED_MINIBOSSES = frozenset(b for b, v in MINIBOSSES.items() if not v.get("stays"))
FIGHTS = {**BOSSES, **MINIBOSSES}
BOSS_ATOMS = {"BOSS_" + b.upper(): b for b in FIGHTS}
DEFAULT_BOSS_REQ = {"normal": [["MEGAMAN"]]}


def default_boss_req(boss_id: str) -> dict:
    """What one fight asks for when the player's boss_logic says nothing about it."""
    return FIGHTS[boss_id].get("req", DEFAULT_BOSS_REQ)


def default_boss_req_text(boss_id: str) -> str:
    """That default in words, for the editor: 'any Mega Man', 'Model A'."""
    words = {**FORM_ITEM, **MACRO_NOTES}
    alternatives = default_boss_req(boss_id)["normal"]
    return " | ".join(" & ".join(words.get(atom, atom) for atom in alt) for alt in alternatives)


DEFEATED_PREFIX = "Defeated: "
DEFEATED_EVENT = {"DEFEATED_" + b.upper(): DEFEATED_PREFIX + v["name"] for b, v in BOSSES.items()}
GOAL_BOSS = "albert"
# The door out of the boss rush of Ouroboros 2: the eight Pseudoroids stand in the way a second
# time, there and with the same requirements, unless the option skips them
BOSS_RUSH_EXIT = "q02 door (1504,720)"
BOSS_RUSH_BOSSES = ("buckfire", "rospark", "chronoforce", "queenbee", "vulturon", "argoyle", "hedgeshock", "bifrost")


def boss_atom(boss_id: str) -> str:
    return "BOSS_" + boss_id.upper()


def boss_location(boss_id: str) -> str:
    """Name of the location, or of the goal anchor, that beating the boss checks."""
    return "Defeat " + BOSSES[boss_id]["name"]


def boss_regions(doc) -> dict:
    """{(room, rid): boss id} for the regions tagged as arenas."""
    out = {}
    for room, rl in (doc.get("rooms") or {}).items():
        for rid, reg in (rl.get("regions") or {}).items():
            b = reg.get("boss")
            if b:
                out[(room, rid)] = b
    return out


def bosses_anchored(doc) -> set:
    """Bosses anchored to their fight: an arena tag, or a BOSS_<ID> atom anywhere."""
    atoms = document_atoms(doc)
    return {BOSS_ATOMS[a] for a in atoms if a in BOSS_ATOMS} | set(boss_regions(doc).values())


def unavailable_atoms(D):
    """Atoms of items the data does not have; they are never met."""
    items = getattr(D, "ITEMS", {})
    return {atom for atom, item in ATOM_ITEM.items() if item not in items}


def atom_catalog(exclude=(), gates=()):
    """Atom list for the editor UI: [{id, group, label}]."""
    out = []
    out.append({"id": HUMAN_ATOM, "group": "form", "label": "Hu/Re (the human form, an item of the character)"})
    for atom, item in FORM_ITEM.items():
        out.append({"id": atom, "group": "form", "label": item})
    out.append({"id": "FORM", "group": "form", "label": "FORM (any of the fourteen forms)"})
    out.append({"id": "MEGAMAN", "group": "form", "label": "MEGAMAN (any of Model A, ZX, H, F, L, P)"})
    out.append(
        {
            "id": "MOBILE",
            "group": "form",
            "label": "MOBILE (the human form or any form that gets around: all but Chronoforce, Bifrost, Rospark)",
        }
    )
    out.append(
        {
            "id": "CLIMB",
            "group": "form",
            "label": "CLIMB (any form that climbs walls: the Mega Men, Buckfire, Vulturon, Queenbee)",
        }
    )
    out.append(
        {
            "id": "BREAKER",
            "group": "form",
            "label": "BREAKER (any block breaker: Model F, Buckfire, Vulturon, Argoyle & Ugoyle, Bifrost)",
        }
    )
    out.append(
        {
            "id": "STAIRS",
            "group": "form",
            "label": "STAIRS (any form that climbs stairs: the human form, the Mega Men, Argoyle & Ugoyle, Hedgeshock)",
        }
    )
    for n in range(1, len(FORM_ITEM) + 1):
        out.append({"id": "FORMS>=%d" % n, "group": "form", "label": "Forms owned x%d" % n})
    for name, (item, copies) in COUNT_ATOMS.items():
        for n in range(1, copies + 1):
            out.append({"id": "%s>=%d" % (name, n), "group": "life", "label": "%s x%d" % (item, n)})
    for k, v in MISSION_EVENT.items():
        out.append({"id": k, "group": "mission", "label": v[len(CLEARED_PREFIX) :] + " (cleared)"})
    for n in range(1, len(MISSION_EVENT) + 1):
        out.append({"id": "MISSIONS>=%d" % n, "group": "mission", "label": "Missions cleared x%d" % n})
    for atom, item in KEY_ITEM.items():
        out.append({"id": atom, "group": "key", "label": item})
    for atom, item in CHIP_ITEM.items():
        out.append({"id": atom, "group": "chip", "label": item + " (chip, made progression if a rule asks for it)"})
    for atom in CHARACTER_ATOMS:
        out.append({"id": atom, "group": "character", "label": "Playing as %s" % atom.capitalize()})
    out.append({"id": GOAL_ATOM, "group": "gate", "label": "Goal requirement met (the player's YAML)"})
    out.append({"id": LADDER_ATOM, "group": "gate", "label": "Ladder of Hunter's Camp 2 (YAML option camp_ladder)"})
    for flag in gates:
        out.append({"id": "GATE_%d" % flag, "group": "gate", "label": "Story gate %d open (its requirement)" % flag})
    for atom, bid in BOSS_ATOMS.items():
        b = FIGHTS[bid]
        out.append(
            {
                "id": atom,
                "group": "boss",
                "label": "%s (%s%s) - %s, or the YAML's requirement"
                % (
                    b["name"],
                    room_label(b["room"]),
                    ", mini-boss" if bid in MINIBOSSES else "",
                    default_boss_req_text(bid),
                ),
            }
        )
    for atom, event in DEFEATED_EVENT.items():
        out.append({"id": atom, "group": "boss", "label": event[len(DEFEATED_PREFIX) :] + " (defeated)"})
    return [a for a in out if a["id"] not in set(exclude)]


def reach_atom(room: str, rid: str = "main") -> str:
    return "REACH(%s/%s)" % (room.lower(), rid or "main")


def reach_target(atom: str):
    """(room, region id) of a REACH atom, or None."""
    m = _REACH_RE.match(atom or "")
    return (m.group(1).lower(), m.group(2) or "main") if m else None


def canonical_atom(tok: str):
    """Normalized atom, or None if it does not exist."""
    target = reach_target(tok.strip().replace(" ", ""))
    if target:
        return reach_atom(*target)
    t = tok.strip().upper().replace(" ", "")
    if (
        t in ATOM_ITEM
        or t in MISSION_EVENT
        or t in MACRO_ATOMS
        or t in BOSS_ATOMS
        or t in DEFEATED_EVENT
        or t in HOST_ATOMS
        or _GATE_RE.match(t)
    ):
        return t
    m = _COUNT_RE.match(t)
    if m and (m.group(1) in COUNT_ATOMS or m.group(1) in LIST_COUNT_ATOMS):
        n = int(m.group(2))
        if n < 1:
            return None
        return "%s>=%d" % (m.group(1), n)
    return None


def is_valid_atom(tok: str) -> bool:
    return isinstance(tok, str) and canonical_atom(tok) is not None


def gate_atoms(atoms) -> set:
    """Flag numbers of the GATE_<n> atoms among these."""
    return {int(m.group(1)) for m in map(_GATE_RE.match, atoms) if m}


# DNF: a list of alternatives, each a list of atoms


def dnf_normalize(dnf):
    """Drops duplicate atoms and alternatives, and any alternative that contains another."""
    alts = []
    for alt in dnf:
        s = []
        for a in alt:
            if a not in s:
                s.append(a)
        alts.append(s)
    keep = []
    for i, a in enumerate(alts):
        sa = set(a)
        absorbed = False
        for j, b in enumerate(alts):
            if i == j:
                continue
            sb = set(b)
            if sb < sa or (sb == sa and j < i):
                absorbed = True
                break
        if not absorbed:
            keep.append(a)
    return keep


def dnf_and(a, b):
    return dnf_normalize([x + y for x in a for y in b])


def dnf_or(a, b):
    return dnf_normalize(list(a) + list(b))


DNF_TRUE = [[]]
DNF_FALSE = []

_TOK = re.compile(r"\s*(REACH\s*\([^)]*\)|[A-Za-z_][A-Za-z0-9_]*(?:\s*>=\s*\d+)?|&&|\|\||[&|()+,])", re.IGNORECASE)


def _tokens(expr: str):
    out, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOK.match(expr, pos)
        if not m:
            raise ValueError("invalid expression %r at position %d" % (expr, pos))
        out.append(m.group(1).replace(" ", ""))
        pos = m.end()
    return out


def parse_expr(expr: str):
    """Parses a text requirement into a DNF; ValueError on bad syntax or an unknown atom."""
    if expr is None:
        return DNF_TRUE
    toks = _tokens(expr)
    if not toks:
        return DNF_TRUE
    dnf, i = _parse_or(toks, 0)
    if i != len(toks):
        raise ValueError("unexpected trailing tokens in %r" % expr)
    return dnf


def _is_and(t):
    return t in ("&", "&&", "+", ",") or t.upper() == "AND"


def _is_or(t):
    return t in ("|", "||") or t.upper() == "OR"


def _parse_or(toks, i):
    node, i = _parse_and(toks, i)
    while i < len(toks) and _is_or(toks[i]):
        rhs, i = _parse_and(toks, i + 1)
        node = dnf_or(node, rhs)
    return node, i


def _parse_and(toks, i):
    node, i = _parse_atom(toks, i)
    while i < len(toks) and _is_and(toks[i]):
        rhs, i = _parse_atom(toks, i + 1)
        node = dnf_and(node, rhs)
    return node, i


def _parse_atom(toks, i):
    if i >= len(toks):
        raise ValueError("incomplete expression")
    t = toks[i]
    if t == "(":
        node, i = _parse_or(toks, i + 1)
        if i >= len(toks) or toks[i] != ")":
            raise ValueError("missing ')'")
        return node, i + 1
    up = t.upper()
    if up in CONST_TRUE:
        return DNF_TRUE, i + 1
    if up in CONST_FALSE:
        return DNF_FALSE, i + 1
    a = canonical_atom(t)
    if a is None:
        raise ValueError("unknown atom %r" % t)
    return [[a]], i + 1


def dnf_to_text(dnf) -> str:
    """Renders a DNF as text: 'free', 'never', or alternatives joined by '|'."""
    if not dnf:
        return "never"
    if any(len(alt) == 0 for alt in dnf):
        return "free"
    return " | ".join(" & ".join(alt) for alt in dnf)


# REQ: {tier: DNF}


def req_free():
    return {"normal": [[]]}


def req_from_expr(expr, tier="normal"):
    return {tier: parse_expr(expr)}


def req_alternatives(req, tier="expert"):
    """Effective DNF at tier, tiers being cumulative; None means free."""
    if req is None:
        return DNF_TRUE
    alts = []
    for t in TIERS[: TIERS.index(tier) + 1]:
        alts.extend(req.get(t) or [])
    return dnf_normalize(alts)


def req_is_free(req, tier="normal"):
    return any(len(a) == 0 for a in req_alternatives(req, tier))


def req_is_never(req, tier="expert"):
    """Whether the requirement has no alternative at tier."""
    return len(req_alternatives(req, tier)) == 0


def req_atoms(req):
    out = set()
    for t in TIERS:
        for alt in (req or {}).get(t) or []:
            out.update(alt)
    return out


def document_atoms(doc):
    """All atoms used in the document."""
    out = set()
    for rl in doc.get("rooms", {}).values():
        out |= req_atoms(rl.get("req"))
        for c in rl.get("conns", []):
            out |= req_atoms(c.get("req"))
    for coll in ("checks", "edges", "gates"):
        for v in doc.get(coll, {}).values():
            out |= req_atoms(v.get("req"))
    return out


def progression_items(atoms):
    """Useful items that these atoms turn into progression.

    Archipelago only tracks progression items in its state, so anything a rule needs must be one.
    """
    used = set()
    for a in atoms:
        if a in CHIP_ITEM:
            used.add(CHIP_ITEM[a])
        m = _COUNT_RE.match(a)
        if m and m.group(1) in COUNT_ATOMS:
            used.add(COUNT_ATOMS[m.group(1)][0])
    return used


def count_items_used(doc):
    return progression_items(document_atoms(doc))


# Intermediate representation (IR) of the rules

# A requirement becomes a tree of plain tuples, (kind, ...), that the compiler to Archipelago rules
# and the exporters of the generated files all consume, so what is read is what is evaluated.
# The node kinds are the cases of ir_to_dict; the named aliases expand through MACRO_IR.
IR_TRUE, IR_FALSE = ("true",), ("false",)


def _forms(atoms) -> tuple:
    return tuple(FORM_ITEM[m] for m in (atoms or FORM_ITEM))


MACRO_IR = {
    HUMAN_ATOM: (
        "or",
        (("has_if", HUMAN_ITEM[0], CHARACTER_OPTION, 0), ("has_if", HUMAN_ITEM[1], CHARACTER_OPTION, 1)),
    ),
    GOAL_ATOM: ("goal",),
    CHARACTER_ATOMS[0]: ("option_true", CHARACTER_OPTION, 0),
    CHARACTER_ATOMS[1]: ("option_true", CHARACTER_OPTION, 1),
    LADDER_ATOM: ("option_true", LADDER_OPTION, 1),
}
for _name, (_forms_of, _with_human) in MACRO_FORMS.items():
    _node = ("has_any", _forms(_forms_of))
    MACRO_IR[_name] = ("or", (("macro", HUMAN_ATOM), _node)) if _with_human else _node


def ir_and(nodes):
    """AND of IR nodes, flattened: a false child wins, true children and repeats drop out."""
    out = []
    for n in nodes:
        if n[0] == "false":
            return IR_FALSE
        for c in n[1] if n[0] == "and" else (n,):
            if c[0] != "true" and c not in out:
                out.append(c)
    if not out:
        return IR_TRUE
    return out[0] if len(out) == 1 else ("and", tuple(out))


def ir_or(nodes):
    """OR of IR nodes, flattened: a true child wins, false children and repeats drop out."""
    out = []
    for n in nodes:
        if n[0] == "true":
            return IR_TRUE
        for c in n[1] if n[0] == "or" else (n,):
            if c[0] != "false" and c not in out:
                out.append(c)
    if not out:
        return IR_FALSE
    return out[0] if len(out) == 1 else ("or", tuple(out))


def atom_ir(atom, gates=()):
    """IR of one atom; `gates` are the story gates the document gives a requirement."""
    if atom in MACRO_IR:
        return ("macro", atom)
    if atom in BOSS_ATOMS:
        return ("boss", BOSS_ATOMS[atom])
    m = _GATE_RE.match(atom)
    if m:
        flag = int(m.group(1))
        return ("gate", flag) if flag in gates else IR_TRUE
    target = reach_target(atom)
    if target:
        return ("reach", region_name(*target))
    if atom in ATOM_ITEM:
        return ("has", ATOM_ITEM[atom], 1)
    if atom in MISSION_EVENT or atom in DEFEATED_EVENT:
        return ("has", MISSION_EVENT.get(atom) or DEFEATED_EVENT[atom], 1)
    m = _COUNT_RE.match(atom)
    if m and m.group(1) in COUNT_ATOMS:
        return ("has", COUNT_ATOMS[m.group(1)][0], int(m.group(2)))
    if m and m.group(1) in LIST_COUNT_ATOMS:
        names, n = tuple(LIST_COUNT_ATOMS[m.group(1)][0]), int(m.group(2))
        # a form owned twice is still one form; the mission events exist once each
        return ("has_from_list_unique" if m.group(1) == "FORMS" else "has_from_list", names, n)
    raise ValueError("unknown atom %r" % atom)


def req_ir(req, tier, gates=()):
    """IR of a requirement at tier: the OR of its alternatives, each the AND of its atoms."""
    return ir_or([ir_and([atom_ir(a, gates) for a in alt]) for alt in req_alternatives(req, tier)])


def gate_table(doc, tier) -> dict:
    """{flag: IR} of the story gates the document gives a requirement, each one expanded.

    A gate may name another gate; one that appears inside its own expansion reads as open.
    """
    gates = {int(flag): g.get("req") for flag, g in doc.get("gates", {}).items() if g.get("req") is not None}

    def expand(flag, stack):
        if flag in stack:
            return IR_TRUE
        ir = req_ir(gates[flag], tier, gates)
        return ir_expand_gates(ir, {f: expand(f, stack + (flag,)) for f in _gates_in(ir)})

    return {flag: expand(flag, ()) for flag in gates}


def _gates_in(ir) -> set:
    if ir[0] == "gate":
        return {ir[1]}
    if ir[0] in ("and", "or"):
        return set().union(*(_gates_in(c) for c in ir[1]))
    return set()


def ir_expand_gates(ir, table):
    """The IR with every gate replaced by its expansion from table."""
    if ir[0] == "gate":
        return table[ir[1]]
    if ir[0] == "and":
        return ir_and([ir_expand_gates(c, table) for c in ir[1]])
    if ir[0] == "or":
        return ir_or([ir_expand_gates(c, table) for c in ir[1]])
    return ir


def ir_prune(ir, present):
    """The IR with every region outside `present` unreachable: the world leaves out the regions
    nothing leads to."""
    if ir[0] == "reach":
        return ir if ir[1] in present else IR_FALSE
    if ir[0] == "and":
        return ir_and([ir_prune(c, present) for c in ir[1]])
    if ir[0] == "or":
        return ir_or([ir_prune(c, present) for c in ir[1]])
    return ir


def ir_regions(ir) -> set:
    """Regions the IR asks to reach, through its macros and gates."""
    if ir[0] == "reach":
        return {ir[1]}
    if ir[0] in ("and", "or"):
        return set().union(*(ir_regions(c) for c in ir[1]))
    return set()


# The rules of the world: entrances and locations

# Logic level the world ships. The document also carries expert alternatives (tricks, tight
# jumps); they are not offered as an option yet.
TIER = "normal"
START_ENTRANCE = "Start"
VICTORY = "Victory"


def fallback_rooms(world, entry: dict) -> list:
    """Rooms an unplaced location stands for: its own room, or every room of its area."""
    if entry.get("room") in world["rooms"]:
        return [entry["room"]]
    return list(world["areas"].get(entry.get("area"), {}).get("rooms", []))


def location_events(world) -> dict:
    """{anchor location: [(event location, event item)]}: the missions and bosses leave an event
    behind, and the goal boss the Victory event, placed and ruled like their anchor."""
    out = {}
    for name, v in world["locations"].items():
        if v.get("category") == "mission":
            event = CLEARED_PREFIX + name[len(MISSION_PREFIX) :]
            out.setdefault(name, []).append((event, event))
    for bid in BOSSES:
        event = DEFEATED_PREFIX + BOSSES[bid]["name"]
        out.setdefault(boss_location(bid), []).append((event, event))
    out.setdefault(boss_location(GOAL_BOSS), []).append((boss_location(GOAL_BOSS) + " (goal)", VICTORY))
    return out


def _arena_ir(boss_of, room, rid):
    bid = boss_of.get((room, rid))
    return ("boss", bid) if bid else IR_TRUE


def _boss_rush_ir():
    return ir_or([("option_true", RUSH_OPTION, 1), ir_and([("boss", bid) for bid in BOSS_RUSH_BOSSES])])


def transport_ir(world, edge) -> tuple:
    """IR of a warp out of the Transerver network: the item that opens its destination with and
    without warpsanity; the hub is always open and a destination nothing opens is never reached."""
    dst = edge["dst"]
    if dst in world["transport_always"]:
        return IR_TRUE
    alternatives = []
    if dst in world["transport_access"]:
        alternatives.append(("has_if", world["transport_access"][dst], WARPSANITY_OPTION, 1))
    if dst in world["area_access"]:
        alternatives.append(("has_if", world["area_access"][dst], WARPSANITY_OPTION, 0))
    return ir_or(alternatives)


def entrance_rules(world, doc, members, tier, faults=None) -> list:
    """[(name, source region, destination region, IR)] of every entrance the document defines: the
    start, then per room its drawn connections and its edges.

    An edge's rule is the AND of its story gate, the entry requirement of the destination room when
    it changes room, its extra cost, the Transerver rule and the boss of the landing arena. What the
    document makes impossible is left out; a rule that cannot be built reads as never, its error in `faults`.
    """
    gates = gate_table(doc, tier)
    boss_of = boss_regions(doc)
    edge_ov = doc.get("edges", {})
    start_room, start_rid = world["start"]["room"], start_region(world, doc)

    def guarded(name, build):
        try:
            return build()
        except (ValueError, KeyError, TypeError) as e:
            if faults is None:
                raise
            faults[name] = str(e)
            return IR_FALSE

    def door_ir(d, dst_rid):
        return ir_and(
            [
                ("gate", d["gate"]) if d.get("gate") in gates else IR_TRUE,
                req_ir(doc["rooms"][d["dst"]].get("req"), tier, gates) if d["src"] != d["dst"] else IR_TRUE,
                req_ir(edge_ov.get(d["name"], {}).get("req"), tier, gates),
                transport_ir(world, d) if d["kind"] == "warp" else IR_TRUE,
                _boss_rush_ir() if d["name"] == BOSS_RUSH_EXIT else IR_TRUE,
                _arena_ir(boss_of, d["dst"], dst_rid),
            ]
        )

    out = [
        (
            START_ENTRANCE,
            MENU,
            region_name(start_room, start_rid),
            guarded(
                START_ENTRANCE,
                lambda: ir_and(
                    [
                        req_ir(doc["rooms"][start_room].get("req"), tier, gates),
                        _arena_ir(boss_of, start_room, start_rid),
                    ]
                ),
            ),
        )
    ]
    for room, rl in doc["rooms"].items():
        for c in rl.get("conns", []):
            name = connection_name(room, c)
            ir = guarded(name, lambda: ir_and([req_ir(c.get("req"), tier, gates), _arena_ir(boss_of, room, c["to"])]))
            if ir != IR_FALSE or name in (faults or {}):
                out.append((name, region_name(room, c["from"]), region_name(room, c["to"]), ir))
        for d in world["edges"]:
            if d["src"] != room:
                continue
            src_rid = members[d["src"]].get(d["name"], "main")
            dst_rid = members[d["dst"]].get(d["name"] + "@in", "main")
            if d["src"] == d["dst"] and src_rid == dst_rid:
                continue  # a door within one region
            ir = guarded(d["name"], lambda: door_ir(d, dst_rid))
            if ir != IR_FALSE or d["name"] in (faults or {}):
                out.append((d["name"], region_name(d["src"], src_rid), region_name(d["dst"], dst_rid), ir))
    return out


def connection_name(room, conn) -> str:
    return "%s: %s -> %s" % (room, conn["from"], conn["to"])


def room_regions(room, needed) -> list:
    """The regions of a room the start can lead to: its main region alone when it is one of them."""
    names = sorted(n for n in needed if n == room or n.startswith(room + "/"))
    return [room] if room in names else names


def location_rule(world, doc, members, needed, name, tier, gates=None, faults=None) -> tuple:
    """(parent region, IR) of a location.

    One placement: the region of its point. Several: Field, reaching any of them. None: its room,
    or Field with every room of its area, a room being reached through its main region or, when it
    has been carved up, any of its regions. A requirement that cannot be built reads as never and
    its error goes into `faults` (a dict by location name).
    """
    gates = gate_table(doc, tier) if gates is None else gates
    placed = [region_name(room, members[room].get(name, "main")) for room, _ in check_placements(world, doc, name)]
    if len(placed) == 1:
        parent, base = placed[0], IR_TRUE
    elif placed:
        parent, base = FIELD, ir_or([("reach", r) for r in placed])
    else:
        alternatives = [room_regions(room, needed) for room in fallback_rooms(world, world["locations"][name])]
        if len(alternatives) == 1 and len(alternatives[0]) == 1:
            parent, base = alternatives[0][0], IR_TRUE
        else:
            parent, base = FIELD, ir_and([ir_or([("reach", r) for r in alts]) for alts in alternatives])
    try:
        req = req_ir(doc.get("checks", {}).get(name, {}).get("req"), tier, gates)
    except (ValueError, KeyError, TypeError) as e:
        if faults is None:
            raise
        faults[name], req = str(e), IR_FALSE
    return parent, ir_and([base, req])


# Geometry


def point_in_poly(pt, poly) -> bool:
    """Ray-casting point-in-polygon test."""
    if not poly or len(poly) < 3:
        return False
    x, y = pt
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xc = (xj - xi) * (y - yi) / float(yj - yi) + xi
            if x < xc:
                inside = not inside
        j = i
    return inside


def poly_area(poly) -> float:
    """Shoelace area of a polygon."""
    if not poly or len(poly) < 3:
        return 0.0
    s = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def region_of_point(room_logic, pt):
    """Region id of the smallest polygon containing pt; 'main' if none."""
    best, best_area = "main", None
    for rid, r in (room_logic.get("regions") or {}).items():
        poly = r.get("poly")
        if rid == "main" or not poly:
            continue
        if point_in_poly(pt, poly):
            a = poly_area(poly)
            if best_area is None or a < best_area:
                best, best_area = rid, a
    return best


# World data


def room_label(code: str) -> str:
    """Short label of a room code: a01 is A-1."""
    m = re.match(r"^([a-z])(\d{2})$", code)
    if not m:
        return code
    return "%s-%d" % (m.group(1).upper(), int(m.group(2)))


def build_world(D):
    """Plain view of the data package for this module: rooms, labels, locations, edges, transport."""
    edges = [
        {
            "name": d.name,
            "src": d.src,
            "dst": d.dst,
            "kind": d.kind,
            "gate": d.gate,
            "pos": list(d.pos) if d.pos else None,
            "dst_pos": list(d.dst_pos) if d.dst_pos else None,
        }
        for d in D.DOORS
    ]
    rooms = list(D.ROOMS) + [D.TRANSPORT_ROOM]
    labels = {r: v.label for r, v in D.ROOMS.items()}
    labels[D.TRANSPORT_ROOM] = "Transerver Network"
    sizes = {r: list(v.size) for r, v in D.ROOMS.items()}
    sizes[D.TRANSPORT_ROOM] = list(D.TRANSPORT_ROOM_SIZE)
    locs = {}
    for name, v in D.LOCATIONS.items():
        # a mission names its area too: where it falls back to if its room is not one of the world's
        locs[name] = {
            "category": v.category,
            "room": v.room,
            "area": v.room[0] if v.category == "mission" else None,
            "pos": list(v.pos) if v.pos else None,
            "detect": True,
            "active": v.active,
        }
    # the goal is no location of the data; this entry lets the document place it like one
    goal = BOSSES[GOAL_BOSS]
    locs[boss_location(GOAL_BOSS)] = {
        "category": "goal",
        "room": goal["room"],
        "area": None,
        "pos": None,
        "detect": False,
    }
    return {
        "rooms": rooms,
        "room_label": labels,
        "room_size": sizes,
        "areas": {k: {"name": name, "rooms": [r for r in D.ROOMS if r[0] == k]} for k, name in D.AREAS.items()},
        "locations": locs,
        "edges": edges,
        "transport": D.TRANSPORT_ROOM,
        # what opens each destination with warpsanity; without it only AREA_ACCESS has items
        "transport_access": dict(D.WARP_ACCESS),
        "area_access": dict(D.AREA_ACCESS),
        "transport_always": list(D.TRANSPORT_ALWAYS),
        "gates": list(D.DOOR_GATES),
        "start": {"room": D.START.room, "pos": list(D.START.pos)},
    }


# Logic document


def empty_room():
    """A room with only its main region."""
    return {
        "req": None,
        "note": "",
        "regions": {"main": {"name": "Main", "poly": None, "color": "#8ab4f8", "note": ""}},
        "conns": [],
        "members": {},
    }


def empty_logic(world=None):
    """An empty document, with an entry for every room of world."""
    doc = {
        "format": FORMAT_VERSION,
        "tiers": list(TIERS),
        "rooms": {},
        "placed": {},
        "edges": {},
        "checks": {},
        "gates": {},
    }
    for r in (world or {}).get("rooms", []):
        doc["rooms"][r] = empty_room()
    return doc


def normalize_logic(doc, world=None):
    """Fills in the missing keys of a partial document, in place."""
    base = empty_logic()
    for k, v in base.items():
        if k not in doc:
            doc[k] = v
    for r in (world or {}).get("rooms", []):
        doc["rooms"].setdefault(r, empty_room())
    for r in doc["rooms"].values():
        r.setdefault("regions", {})
        r["regions"].setdefault("main", empty_room()["regions"]["main"])
        r.setdefault("conns", [])
        r.setdefault("members", {})
        r.setdefault("req", None)
        r.setdefault("note", "")
    return doc


def load_logic(path, world=None):
    """Loads and normalizes a document; a missing file yields an empty one."""
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except FileNotFoundError:
        return empty_logic(world)
    return normalize_logic(doc, world)


def save_logic(path, doc):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def region_name(room, rid):
    """Archipelago region name: the room code for main, room/rid otherwise."""
    return room if rid == "main" else "%s/%s" % (room, rid)


def edge_endpoints(world, doc, edge):
    """(exit pos, landing pos) of an edge; hand-placed positions win over the data's."""
    ov = doc.get("edges", {}).get(edge["name"], {})
    pos = ov.get("pos") or edge.get("pos")
    dst_pos = ov.get("dst_pos") or edge.get("dst_pos")
    if dst_pos and dst_pos[0] is None:
        dst_pos = None
    return pos, dst_pos


def check_placements(world, doc, name):
    """[(room, pos)] where a location counts: its data position, or its hand placements."""
    v = world["locations"].get(name)
    if v is None:
        return []
    if v.get("pos") and v.get("room") in doc["rooms"]:
        return [(v["room"], v["pos"])]
    p = doc.get("placed", {}).get(name)
    items = p if isinstance(p, list) else ([p] if p else [])
    return [
        (q["room"], q.get("pos"))
        for q in items
        if isinstance(q, dict) and q.get("room") in doc["rooms"] and q.get("pos")
    ]


def check_position(world, doc, name):
    """(room, pos) of a location's first placement, or (None, None)."""
    pl = check_placements(world, doc, name)
    return pl[0] if pl else (None, None)


def resolve_members(world, doc):
    """{room: {node: rid}} for checks, exits and '<edge>@in' landings, honoring members."""
    out = {r: {} for r in doc["rooms"]}

    def put(room, node, pos):
        if room not in out:
            return
        ov = doc["rooms"][room].get("members", {}).get(node)
        if ov and ov in doc["rooms"][room]["regions"]:
            out[room][node] = ov
        elif pos:
            out[room][node] = region_of_point(doc["rooms"][room], pos)
        else:
            out[room][node] = "main"

    for name in world["locations"]:
        for room, pos in check_placements(world, doc, name):
            put(room, name, pos)
    for e in world["edges"]:
        pos, dst_pos = edge_endpoints(world, doc, e)
        put(e["src"], e["name"], pos)
        put(e["dst"], e["name"] + "@in", dst_pos)
    return out


def start_region(world, doc) -> str:
    """Region id, inside the starting room, of the point where a new game begins."""
    start = world["start"]
    return region_of_point(doc["rooms"][start["room"]], start["pos"])


def global_reachability(world, doc, members, tier="expert", access=None):
    """Regions a new game can ever lead to: connections and room edges whose requirement is not
    never, every story gate taken as openable and the warps of `access` (destination rooms; by
    default those of warpsanity). What the world prunes at generation."""
    links = {}
    for room, rl in doc["rooms"].items():
        for c in rl.get("conns", []):
            if not req_is_never(c.get("req"), tier):
                links.setdefault(region_name(room, c["from"]), set()).add(region_name(room, c["to"]))
    access = set(world["transport_access"] if access is None else access) | set(world["transport_always"])
    edge_ov, gates = doc.get("edges", {}), doc.get("gates", {})
    for d in world["edges"]:
        src_rid = members[d["src"]].get(d["name"], "main")
        dst_rid = members[d["dst"]].get(d["name"] + "@in", "main")
        if d["src"] == d["dst"] and src_rid == dst_rid:
            continue
        if d["kind"] == "warp" and d["dst"] not in access:
            continue
        reqs = (
            edge_ov.get(d["name"], {}).get("req"),
            gates.get(str(d["gate"]), {}).get("req") if d.get("gate") is not None else None,
            doc["rooms"][d["dst"]].get("req") if d["src"] != d["dst"] else None,
        )
        if any(req is not None and req_is_never(req, tier) for req in reqs):
            continue
        links.setdefault(region_name(d["src"], src_rid), set()).add(region_name(d["dst"], dst_rid))
    seen, frontier = set(), [region_name(world["start"]["room"], start_region(world, doc))]
    while frontier:
        name = frontier.pop()
        if name not in seen:
            seen.add(name)
            frontier.extend(links.get(name, ()))
    return seen


def room_graph(world, doc, room, members, tier="expert"):
    """[(from, to, kind, ref)] inside a room: connections and internal edges that change region."""
    rl = doc["rooms"][room]
    edges = []
    for c in rl.get("conns", []):
        if req_is_never(c.get("req"), tier):
            continue
        edges.append((c["from"], c["to"], "conn", c))
    for e in world["edges"]:
        if e["src"] != room or e["dst"] != room:
            continue
        a = members[room].get(e["name"], "main")
        b = members[room].get(e["name"] + "@in", "main")
        if a != b:
            edges.append((a, b, "internal", e))
    return edges


def room_entries(world, doc, room, members):
    """Regions through which the room is entered from outside, the start of the game included."""
    entries = set()
    for e in world["edges"]:
        if e["dst"] == room and e["src"] != room:
            entries.add(members[room].get(e["name"] + "@in", "main"))
    if room == world["start"]["room"]:
        entries.add(start_region(world, doc))
    return entries


def local_reachability(world, doc, room, members, tier="expert"):
    """Regions reachable inside the room by topology alone, ignoring requirements."""
    reach = set(room_entries(world, doc, room, members))
    graph = room_graph(world, doc, room, members, tier)
    changed = True
    while changed:
        changed = False
        for a, b, _k, _r in graph:
            if a in reach and b not in reach:
                reach.add(b)
                changed = True
    return reach


# Validation


def validate(world, doc, unavailable=()):
    """Validates the document against the world; returns {errors, warnings, unsure, unplaced}.

    unavailable: atoms whose item is not in the pool; a rule that uses one gets a warning.
    """
    errors, warnings = [], []
    unavailable = set(unavailable)
    boss_tags = {}
    known_gates = set(world["gates"])

    def chk_atoms(req, where):
        atoms = req_atoms(req)
        used = atoms & unavailable
        if used:
            warnings.append("%s: uses %s, which is not in the pool (never met)" % (where, ", ".join(sorted(used))))
        for flag in sorted(gate_atoms(atoms) - known_gates):
            errors.append(
                "%s: GATE_%d is not a story gate of the game (gates: %s)"
                % (where, flag, ", ".join(str(g) for g in sorted(known_gates)))
            )
        for atom in sorted(atoms):
            target = reach_target(atom)
            if target and target[1] not in doc.get("rooms", {}).get(target[0], {}).get("regions", {}):
                errors.append("%s: %s names a region the document does not have" % (where, atom))

    rooms = doc["rooms"]
    for r in world["rooms"]:
        if r not in rooms:
            errors.append("room %s is missing from the document" % r)
    for r, rl in rooms.items():
        if r not in world["rooms"]:
            errors.append("unknown room %r" % r)
            continue
        regs = rl.get("regions", {})
        if "main" not in regs:
            errors.append("%s: main region is missing" % r)
        for rid, reg in regs.items():
            if rid != "main" and (not reg.get("poly") or len(reg["poly"]) < 3):
                errors.append("%s/%s: the region has no polygon (at least 3 vertices)" % (r, rid))
            b = reg.get("boss")
            if b is not None:
                if b not in FIGHTS:
                    errors.append("%s/%s: unknown boss %r (ids: %s)" % (r, rid, b, ", ".join(sorted(FIGHTS))))
                elif b in boss_tags:
                    errors.append(
                        "%s/%s: boss %r is already tagged in %s/%s (one arena per boss)" % (r, rid, b, *boss_tags[b])
                    )
                else:
                    boss_tags[b] = (r, rid)
                    if FIGHTS[b]["room"] != r:
                        warnings.append(
                            "%s/%s: boss %s was expected in %s" % (r, rid, FIGHTS[b]["name"], FIGHTS[b]["room"])
                        )
        seen = set()
        for c in rl.get("conns", []):
            if c.get("from") not in regs or c.get("to") not in regs:
                errors.append("%s: connection %s->%s with unknown region" % (r, c.get("from"), c.get("to")))
            if c.get("from") == c.get("to"):
                errors.append("%s: connection from %s to itself" % (r, c.get("from")))
            k = (c.get("from"), c.get("to"))
            if k in seen:
                errors.append("%s: duplicate connection %s->%s" % (r, k[0], k[1]))
            seen.add(k)
            _check_req(c.get("req"), "%s connection %s->%s" % (r, k[0], k[1]), errors)
            chk_atoms(
                c.get("req"),
                "%s connection %s->%s"
                % (r, regs.get(k[0], {}).get("name", k[0]), regs.get(k[1], {}).get("name", k[1])),
            )
        for node, rid in rl.get("members", {}).items():
            if rid not in regs:
                errors.append("%s: override of %r to unknown region %r" % (r, node, rid))
        _check_req(rl.get("req"), "%s (entry)" % r, errors, allow_none=True)
        chk_atoms(rl.get("req"), "%s (entry)" % r)
    for name, p in doc.get("placed", {}).items():
        if name not in world["locations"]:
            errors.append("placed: unknown location %r" % name)
            continue
        for q in p if isinstance(p, list) else [p]:
            if not isinstance(q, dict) or q.get("room") not in rooms:
                errors.append("placed: %r in unknown room %r" % (name, q.get("room") if isinstance(q, dict) else q))
    edge_names = {e["name"] for e in world["edges"]}
    for name, ov in doc.get("edges", {}).items():
        if name not in edge_names:
            errors.append("edges: unknown edge %r" % name)
        _check_req(ov.get("req"), "edge %s" % name, errors, allow_none=True)
        chk_atoms(ov.get("req"), "edge %s" % name)
    for name, ch in doc.get("checks", {}).items():
        if name not in world["locations"]:
            errors.append("checks: unknown location %r" % name)
        _check_req(ch.get("req"), "check %s" % name, errors, allow_none=True)
        chk_atoms(ch.get("req"), "check %s" % name)
    for flag, g in doc.get("gates", {}).items():
        if not str(flag).isdigit() or int(flag) not in known_gates:
            errors.append("gates: %r is not a story gate of the game" % flag)
        _check_req(g.get("req"), "gate %s" % flag, errors, allow_none=True)
        chk_atoms(g.get("req"), "gate %s" % flag)
        if "GATE_%s" % flag in req_atoms(g.get("req")):
            errors.append("gate %s: its requirement names the gate itself" % flag)

    anchored = bosses_anchored(doc)
    loose = [b for b in FIGHTS if b not in anchored]
    if loose:
        warnings.append(
            "%d bosses not anchored in the document (nothing asks for their requirement; tag "
            "their arena or put their BOSS_<ID> atom where the fight stands in the way): %s"
            % (len(loose), ", ".join("%s (%s)" % (FIGHTS[b]["name"], FIGHTS[b]["room"]) for b in loose))
        )
    members = resolve_members(world, doc) if not errors else None
    unplaced = [
        n for n, v in world["locations"].items() if v.get("active", True) and check_position(world, doc, n)[0] is None
    ]
    if unplaced:
        warnings.append(
            "%d unplaced locations (they use the room or area of the data): %s"
            % (len(unplaced), ", ".join(sorted(unplaced)))
        )
    idle = [
        n
        for n, v in world["locations"].items()
        if not v.get("active", True) and check_position(world, doc, n)[0] is None
    ]
    if idle:
        warnings.append(
            "%d locations out of the pool for now (quests, the prologue), unplaced and harmless: %s"
            % (len(idle), ", ".join(sorted(idle)[:6]) + ("..." if len(idle) > 6 else ""))
        )
    if members:
        # a pocket of regions nothing leads to from the start fails the generation when a location sits in
        # it; the warps an item opens depend on the mode, so both modes are tried
        modes = (("without warpsanity", world.get("area_access", {})), ("with warpsanity", world["transport_access"]))
        stranded = {}
        for mode, access in modes:
            reached = global_reachability(world, doc, members, "expert", access)
            for name, v in world["locations"].items():
                if not v.get("active"):
                    continue
                for room, _pos in check_placements(world, doc, name):
                    region = region_name(room, members[room].get(name, "main"))
                    if region not in reached:
                        stranded.setdefault((region, mode), []).append(name)
        for (region, mode), names in sorted(stranded.items()):
            errors.append(
                "%s: nothing leads here from the start %s (the pocket is cut off), yet it holds %s"
                % (
                    region,
                    mode,
                    ", ".join(sorted(names)[:4]) + (" and %d more" % (len(names) - 4) if len(names) > 4 else ""),
                )
            )
        for r in world["rooms"]:
            reach = local_reachability(world, doc, r, members, "expert")
            conns_of = {}
            for c in rooms[r].get("conns", []):
                conns_of.setdefault(c["from"], []).append(c)
                conns_of.setdefault(c["to"], []).append(c)
            for rid in rooms[r]["regions"]:
                nodes = [n for n, m in members[r].items() if m == rid]
                if rid not in reach and (nodes or conns_of.get(rid)):
                    # an empty unconnected main is a pattern, not a mistake
                    warnings.append(
                        "%s/%s: region with no possible entry (%d nodes: %s)"
                        % (r, rid, len(nodes), ", ".join(sorted(nodes)[:6]) + ("..." if len(nodes) > 6 else ""))
                    )
                if rid != "main" and not nodes and not conns_of.get(rid):
                    warnings.append("%s/%s: empty region (no checks, doors or connections)" % (r, rid))
            warnings.extend(_region_flow_warnings(world, doc, r, members))
    unsure = 0
    for rl in rooms.values():
        unsure += sum(1 for c in rl.get("conns", []) if c.get("unsure"))
    unsure += sum(1 for v in doc.get("checks", {}).values() if v.get("unsure"))
    unsure += sum(1 for v in doc.get("edges", {}).values() if v.get("unsure"))
    return {"errors": errors, "warnings": warnings, "unsure": unsure, "unplaced": len(unplaced)}


def _region_flow_warnings(world, doc, room, members):
    """Warnings for regions with no way out, isolated regions and unconnected main nodes."""
    out = []
    rl = doc["rooms"][room]
    regs = rl["regions"]
    edges = {e["name"]: e for e in world["edges"]}
    per = {rid: [] for rid in regs}
    for node, rid in members[room].items():
        per.setdefault(rid, []).append(node)
    conn_in = {rid: [c for c in rl.get("conns", []) if c["to"] == rid] for rid in regs}
    conn_out = {rid: [c for c in rl.get("conns", []) if c["from"] == rid] for rid in regs}
    start_rid = start_region(world, doc) if room == world["start"]["room"] else None

    def label(node):
        if node.endswith("@in"):
            e = edges[node[:-3]]
            return "arrival from %s" % world["room_label"].get(e["src"], e["src"])
        if node in edges:
            e = edges[node]
            return "exit to %s" % world["room_label"].get(e["dst"], e["dst"])
        return node

    for rid, nodes in per.items():
        ins, outs = [], []
        for n in nodes:
            if n.endswith("@in"):
                e = edges[n[:-3]]
                if e["src"] != room or members[room].get(n[:-3], "main") != rid:
                    ins.append(n)  # arrives from another room or another region
            elif n in edges:
                e = edges[n]
                if e["dst"] != room or members[room].get(n + "@in", "main") != rid:
                    outs.append(n)  # leaves to another room or another region
        has_in = bool(ins) or bool(conn_in[rid]) or rid == start_rid
        has_out = bool(outs) or bool(conn_out[rid])
        if has_in and not has_out and room != world["transport"]:
            out.append(
                "%s/%s: region with NO EXIT (entered through %s but there is no door or connection back)"
                % (room, rid, ", ".join(label(n) for n in ins[:3]) or "a connection")
            )
        # only doors to other rooms and no way into the rest of the room: an isolated vestibule,
        # unless it joins two or more other rooms (a passage the room itself never needs to reach)
        if rid != "main" and len(regs) > 1 and nodes and not conn_in[rid] and not conn_out[rid]:
            internal_link = any(
                (n in edges and edges[n]["src"] == edges[n]["dst"] and members[room].get(n + "@in", "main") != rid)
                or (n.endswith("@in") and edges[n[:-3]]["src"] == room and members[room].get(n[:-3], "main") != rid)
                for n in nodes
            )
            other_rooms = {edges[n[:-3]]["src"] for n in ins} | {edges[n]["dst"] for n in outs}
            if not internal_link and (ins or outs) and len(other_rooms - {room}) < 2:
                out.append(
                    "%s/%s: region ISOLATED from the rest of the room (only %s; no connections or internal doors)"
                    % (room, rid, ", ".join(label(n) for n in (ins + outs)[:3]))
                )
        if (
            rid == "main"
            and len(regs) > 1
            and nodes
            and not conn_in[rid]
            and not conn_out[rid]
            and not any(
                n in edges and edges[n]["src"] == edges[n]["dst"] and members[room].get(n + "@in", "main") != "main"
                for n in nodes
            )
            and not any(
                n.endswith("@in") and edges[n[:-3]]["src"] == room and members[room].get(n[:-3], "main") != "main"
                for n in nodes
            )
        ):
            unplaced = [
                n
                for n in nodes
                if (n.endswith("@in") and not edge_endpoints(world, doc, edges[n[:-3]])[1])
                or (n in edges and not edge_endpoints(world, doc, edges[n])[0])
            ]
            out.append(
                "%s/main: nodes in Main with no connection to the other regions (%s)%s"
                % (
                    room,
                    ", ".join(label(n) for n in nodes[:6]) + ("..." if len(nodes) > 6 else ""),
                    "; unplaced: " + ", ".join(label(n) for n in unplaced) if unplaced else "",
                )
            )
    return out


def _check_req(req, where, errors, allow_none=False):
    if req is None:
        if not allow_none:
            errors.append("%s: no requirement" % where)
        return
    if not isinstance(req, dict):
        errors.append("%s: malformed requirement" % where)
        return
    for t, dnf in req.items():
        if t not in TIERS:
            errors.append("%s: unknown tier %r" % (where, t))
            continue
        if not isinstance(dnf, list):
            errors.append("%s: invalid DNF in %s" % (where, t))
            continue
        for alt in dnf:
            if not isinstance(alt, list):
                errors.append("%s: invalid alternative in %s" % (where, t))
                continue
            for a in alt:
                if not is_valid_atom(a):
                    errors.append("%s: unknown atom %r" % (where, a))


# Generated files: logic/rules.py (the module the world imports) and logic/rules.json (for trackers)

GAME = "Mega Man ZX Advent"
GENERATED_HEADER = (
    "The access logic of Mega Man ZX Advent: the region graph and the rule of every entrance, location and\n"
    "event, room by room, in the syntax of the Archipelago Rule Builder. Generated from logic/logic.json, drawn\n"
    "in the editor under tools/logic_editor/. Do not edit this file by hand: change the logic in the editor,\n"
    "which rewrites it on every save, or run tools/check_logic.py."
)
JSON_NOTICE = (
    "Generated from logic/logic.json by the logic editor or tools/check_logic.py: the rules of "
    "logic/rules.py serialized as the Archipelago Rule Builder does (Rule.to_dict). Do not edit by hand."
)
EDGE_WORDS = {
    "door": "door",
    "internal": "internal",
    "platform": "platform",
    "script": "story",
    "console": "console",
    "warp": "warp",
}
# The rule classes of the Rule Builder the generated module may import, in its import order
RULE_CLASSES = ("CanReachRegion", "False_", "Has", "HasAny", "HasFromList", "HasFromListUnique", "True_")
MACRO_NOTES = {
    HUMAN_ATOM: "the human form: the item of the character",
    GOAL_ATOM: "the Secret Disks the goal options ask for; open when they ask for none",
    CHARACTER_ATOMS[0]: "playing as Grey",
    CHARACTER_ATOMS[1]: "playing as Ashe",
    LADDER_ATOM: "the camp_ladder option is on",
    "FORM": "any of the fourteen forms",
    "MEGAMAN": "any Mega Man",
    "MOBILE": "every form that gets around on its own, or the human form",
    "CLIMB": "any form that climbs walls",
    "BREAKER": "any block breaker",
    "STAIRS": "any form that climbs stairs, or the human form",
}
FIELD_ACCESS = "Field access"
WIDTH = 120


def _option_dict(option, value, operator="eq") -> dict:
    return {"option": "%s.%s" % (OPTIONS_MODULE, option), "value": value, "operator": operator}


def _rule_dict(name, args=None, options=(), filtered=False, children=None) -> dict:
    out = {"rule": name, "options": list(options), "filtered_resolution": filtered}
    if children is None:
        out["args"] = args or {}
    else:
        out["children"] = children
    return out


def _goal_count() -> dict:
    return {"resolver": "FromOption", "option": "%s.%s" % (OPTIONS_MODULE, DISKS_OPTION), "field": "value"}


def ir_to_dict(ir, gates=None) -> dict:
    """The IR as the Rule Builder serializes the rule it compiles to (Rule.to_dict), gates and
    macros expanded."""
    kind = ir[0]
    if kind == "true":
        return _rule_dict("True_")
    if kind == "false":
        return _rule_dict("False_")
    if kind in ("and", "or"):
        return _rule_dict("And" if kind == "and" else "Or", children=[ir_to_dict(c, gates) for c in ir[1]])
    if kind == "has":
        return _rule_dict("Has", {"item_name": ir[1], "count": ir[2]})
    if kind == "has_if":
        return _rule_dict("Has", {"item_name": ir[1], "count": 1}, [_option_dict(ir[2], ir[3])])
    if kind == "has_any":
        return _rule_dict("HasAny", {"item_names": sorted(set(ir[1]))})
    if kind in ("has_from_list", "has_from_list_unique"):
        name = "HasFromList" if kind == "has_from_list" else "HasFromListUnique"
        return _rule_dict(name, {"item_names": sorted(set(ir[1])), "count": ir[2]})
    if kind == "reach":
        return _rule_dict("CanReachRegion", {"region_name": ir[1]})
    if kind == "option_true":
        return _rule_dict("True_", options=[_option_dict(ir[1], ir[2])])
    if kind == "goal":
        return _rule_dict(
            "Has",
            {"item_name": DISK_ITEM, "count": _goal_count()},
            [_option_dict(GOAL_OPTION, GOAL_KEY, "contains")],
            True,
        )
    if kind == "boss":
        return _rule_dict("BossRequirement", {"boss_id": ir[1]})
    if kind == "gate":
        return ir_to_dict(gates[ir[1]], gates)
    if kind == "macro":
        return ir_to_dict(MACRO_IR[ir[1]], gates)
    raise ValueError("unknown IR node %r" % (ir,))


def _py_str(s) -> str:
    """A Python string literal, double-quoted."""
    return json.dumps(s, ensure_ascii=False)


def _leaf(ir) -> str:
    """A leaf of the IR as a Rule Builder expression; macros and gates by their name."""
    kind = ir[0]
    if kind == "true":
        return "True_()"
    if kind == "false":
        return "False_()"
    if kind == "has":
        return "Has(%s)" % _py_str(ir[1]) if ir[2] == 1 else "Has(%s, %d)" % (_py_str(ir[1]), ir[2])
    if kind == "has_if":
        return "Has(%s, options=[OptionFilter(%s, %r)])" % (_py_str(ir[1]), ir[2], ir[3])
    if kind == "reach":
        return "CanReachRegion(%s)" % _py_str(ir[1])
    if kind == "option_true":
        return "True_(options=[OptionFilter(%s, %r)])" % (ir[1], ir[2])
    if kind == "boss":
        return "BossRequirement(%s)" % _py_str(ir[1])
    if kind == "gate":
        return "GATE_%d" % ir[1]
    if kind == "macro":
        return ir[1]
    raise ValueError("unknown IR node %r" % (ir,))


def _chunks(ir, depth=0) -> list:
    """The expression of an IR node as [[text, depth]] pieces that a line may only break between;
    the depth indents a continuation line."""
    kind = ir[0]
    if kind in ("and", "or"):
        op = "&" if kind == "and" else "|"
        out = []
        for i, c in enumerate(ir[1]):
            paren = kind == "and" and c[0] == "or"
            sub = _chunks(c, depth + 1 if paren else depth)
            if paren:
                sub[0][0] = "(" + sub[0][0]
                sub[-1][0] += ")"
            if i:
                sub[0] = [op + " " + sub[0][0], depth]
            out.extend(sub)
        return out
    if kind in ("has_any", "has_from_list", "has_from_list_unique"):
        name = {"has_any": "HasAny", "has_from_list": "HasFromList", "has_from_list_unique": "HasFromListUnique"}[kind]
        items = [_py_str(i) for i in sorted(set(ir[1]))]
        tail = ")" if kind == "has_any" else ", count=%d)" % ir[2]
        if len(items) == 1:
            return [[name + "(" + items[0] + tail, depth]]
        return (
            [[name + "(" + items[0] + ",", depth]]
            + [[it + ",", depth + 1] for it in items[1:-1]]
            + [[items[-1] + tail, depth + 1]]
        )
    if kind == "goal":
        return [
            ["Has(%s," % _py_str(DISK_ITEM), depth],
            ["count=FromOption(%s)," % DISKS_OPTION, depth + 1],
            ['options=[OptionFilter(%s, %s, operator="contains")],' % (GOAL_OPTION, _py_str(GOAL_KEY)), depth + 1],
            ["filtered_resolution=True)", depth + 1],
        ]
    return [[_leaf(ir), depth]]


def ir_to_py(ir) -> str:
    """The IR as a one-line Rule Builder expression."""
    return " ".join(text for text, _depth in _chunks(ir))


def _statement(head, args, ir, close="", comment="", wrap=False) -> str:
    """`head` + `args` + the expression + `close` on one line when it fits in WIDTH; otherwise the
    head alone, then the rest indented and broken before an operator or an argument. `wrap` adds
    the parentheses a bare assignment needs to continue on the next line."""
    chunks = _chunks(ir)
    expr = " ".join(text for text, _depth in chunks)
    if len(head + args + expr + close) <= WIDTH:
        return head + args + expr + close + comment
    lines, cur = [head + ("(" if wrap else "")], "    " + args
    for i, (text, depth) in enumerate(chunks):
        if i and len(cur) + 1 + len(text) > WIDTH:
            lines.append(cur)
            cur = " " * (4 + 4 * depth) + text
        else:
            cur = cur + text if i == 0 else cur + " " + text
    lines.append(cur + close + (")" if wrap else "") + comment)
    return "\n".join(lines)


def _expert_note(req) -> str:
    """The alternatives the expert tier adds, as text, or ''."""
    extra = list((req or {}).get("expert") or [])
    return "expert adds: " + dnf_to_text(extra) if extra else ""


def _comment(*parts) -> str:
    """A trailing comment out of the parts that are not empty, on one line."""
    text = "   ".join(" ".join(str(p).split()) for p in parts if p)
    return "   # " + text if text else ""


def _bosses_in(ir, gates) -> set:
    """Boss ids the IR names, through its gates."""
    if ir[0] == "boss":
        return {ir[1]}
    if ir[0] in ("and", "or"):
        return set().union(*(_bosses_in(c, gates) for c in ir[1]))
    if ir[0] == "gate":
        return _bosses_in(gates[ir[1]], gates)
    return set()


def _rules_index(world, doc, tier, errors) -> dict:
    """Everything both exporters write, computed once: regions, entrances, locations, events, arenas,
    counted items and the errors; a rule that cannot be built reads as never and is reported."""
    faults = {}
    members = resolve_members(world, doc)
    try:
        gates = gate_table(doc, tier)
    except (ValueError, KeyError) as e:
        gates, faults["gates"] = {}, str(e)
    needed = global_reachability(world, doc, members, tier)
    regions = [MENU, FIELD] + [
        region_name(room, rid)
        for room, rl in doc["rooms"].items()
        for rid in ["main"] + sorted(r for r in rl["regions"] if r != "main")
        if region_name(room, rid) in needed
    ]
    # an entrance out of or into a region the start never leads to would join nothing
    present = set(regions)
    entrances = [e for e in entrance_rules(world, doc, members, tier, faults) if e[1] in present and e[2] in present]
    locations = {}
    for name in world["locations"]:
        try:
            locations[name] = location_rule(world, doc, members, needed, name, tier, gates, faults)
        except (ValueError, KeyError, TypeError) as e:
            locations[name], faults[name] = (FIELD, IR_FALSE), str(e)
    arenas = {}
    for name, src, dst, ir in entrances:
        for bid in _bosses_in(ir, gates):
            arenas.setdefault(bid, dst)
    for name, (parent, ir) in locations.items():
        for bid in _bosses_in(ir, gates):
            arenas.setdefault(bid, parent)
    for (room, rid), bid in boss_regions(doc).items():
        arenas[bid] = region_name(room, rid)
    events = location_events(world)
    return {
        "members": members,
        "gates": gates,
        "entrances": entrances,
        "needed": needed,
        "regions": regions,
        "locations": locations,
        "events": events,
        "faults": faults,
        "arenas": {bid: arenas[bid] for bid in sorted(arenas)},
        "counted": sorted(count_items_used(doc)),
        "errors": list(errors) + ["%s: %s" % (name, msg) for name, msg in faults.items()],
        "start": region_name(world["start"]["room"], start_region(world, doc)),
    }


def _region_title(doc, room, rid) -> str:
    return doc["rooms"][room]["regions"].get(rid, {}).get("name", rid)


def _edge_comment(world, doc, d, dst_rid) -> str:
    """What an edge of the room graph is, for the reader: kind, destination, gate, transport."""
    dst = world["room_label"].get(d["dst"], d["dst"])
    if d["dst"] == d["src"]:
        dst = _region_title(doc, d["dst"], dst_rid)
    elif dst_rid != "main":
        dst += "/" + _region_title(doc, d["dst"], dst_rid)
    text = "%s -> %s" % (EDGE_WORDS.get(d["kind"], d["kind"]), dst)
    if d.get("gate") is not None:
        text += "  gate %d" % d["gate"]
    if d["kind"] == "warp":
        acc, area = world["transport_access"].get(d["dst"]), world["area_access"].get(d["dst"])
        if not acc:
            text += "  always open"
        else:
            text += "  with warpsanity: %s" % acc + ("; without: %s" % area if area else "; without: never")
    return text


def _event_lines(events, name) -> list:
    """The events anchored to a location, which share its region and rule."""
    return [
        "LOCATIONS[%s] = LOCATIONS[%s]" % (_py_str(event_name), _py_str(name))
        + _comment("event" if item == event_name else "the %s event" % item)
        for event_name, item in events.get(name, [])
    ]


def _fault_comment(faults, name) -> str:
    return "ERROR: " + faults[name] if name in faults else ""


def _constants(index, doc) -> list:
    """The module constants: aliases, gates and the tables the world reads besides the rules."""
    L = ["# The atoms the world answers and the form aliases"]
    for name, ir in MACRO_IR.items():
        L.append(_statement("%s = " % name, "", ir, "", _comment(MACRO_NOTES.get(name)), wrap=True))
    gates = index["gates"]
    if gates:
        L.append("")
        L.append("# Story gates (flag): what the story needs before the game opens them")
        for flag in sorted(gates):
            note = doc.get("gates", {}).get(str(flag), {}).get("note")
            L.append(_statement("GATE_%d = " % flag, "", gates[flag], "", _comment(note), wrap=True))
    L.append("")
    L.append(
        "# Errors of the document the rules were generated from; the world refuses to generate while there are any"
    )
    L.append(
        "ERRORS = [%s]"
        % ("" if not index["errors"] else "\n    " + ",\n    ".join(_py_str(e) for e in index["errors"]) + ",\n")
    )
    L.append("# Useful items the rules count, which the world promotes to progression")
    L.append("COUNTED_ITEMS = [%s]" % ", ".join(_py_str(i) for i in index["counted"]))
    L.append("# Boss id -> the region its requirement guards: its tagged arena, or where its atom sits")
    L.append(
        "BOSS_ARENAS = {\n    %s,\n}"
        % ",\n    ".join("%s: %s" % (_py_str(b), _py_str(r)) for b, r in index["arenas"].items())
    )
    L.append("# The region a new game begins in, and every region the start can lead to")
    L.append("START = %s" % _py_str(index["start"]))
    L.append("REGIONS = [\n    %s,\n]" % ",\n    ".join(_py_str(r) for r in index["regions"]))
    L.append("# Event location -> the item it holds; each sits where its anchor location does")
    items = [(event_name, item) for anchored in index["events"].values() for event_name, item in anchored]
    L.append("EVENTS = {\n    %s,\n}" % ",\n    ".join("%s: %s" % (_py_str(e), _py_str(i)) for e, i in items))
    return L


def export_rules_py(world, doc, tier=TIER, errors=()) -> str:
    """The generated logic/rules.py: the region graph and every rule, room by room.

    `errors` are the validation errors of the document; they go into ERRORS so the world refuses
    to generate from a broken document instead of playing an old logic.
    """
    try:
        index = _rules_index(world, doc, tier, errors)
    except Exception as e:  # noqa: BLE001  a document the exporter cannot walk still yields a module that says so
        return _stub_module(list(errors) + ["the exporter failed: %s: %s" % (type(e).__name__, e)])
    members, gates, events, faults = index["members"], index["gates"], index["events"], index["faults"]
    by_src = {}
    for name, src, dst, ir in index["entrances"]:
        by_src.setdefault(src, []).append((name, dst, ir))
    edges = {e["name"]: e for e in world["edges"]}
    start_room, start_rid = world["start"]["room"], start_region(world, doc)
    placed_rooms = {}
    for name in world["locations"]:
        for room, _ in check_placements(world, doc, name):
            placed_rooms.setdefault(name, []).append(room)

    def entrance(name, src, dst, ir, comment):
        return _statement(
            "ENTRANCES[%s] = Edge(" % _py_str(name), "%s, %s, " % (_py_str(src), _py_str(dst)), ir, ")", comment
        )

    def location(name, comment):
        parent, ir = index["locations"][name]
        lines = [_statement("LOCATIONS[%s] = Spot(" % _py_str(name), "%s, " % _py_str(parent), ir, ")", comment)]
        return lines + _event_lines(events, name)

    body = [
        "",
        "# Start of the game",
        entrance(
            START_ENTRANCE,
            MENU,
            index["start"],
            index["entrances"][0][3],
            _comment(_fault_comment(faults, START_ENTRANCE)),
        ),
        "ENTRANCES[%s] = Edge(%s, %s, True_())" % (_py_str(FIELD_ACCESS), _py_str(MENU), _py_str(FIELD))
        + _comment("the locations that stand for more than one region"),
    ]
    for room in world["rooms"]:
        rl = doc["rooms"][room]
        head = "# --- %s [%s]" % (world["room_label"][room], room)
        if rl.get("req"):
            head += "   entry: " + dnf_to_text(req_alternatives(rl["req"], "expert"))
        if not any(region_name(room, rid) in index["needed"] for rid in rl["regions"]):
            head += "   (nothing leads here from the start: not in the world)"
        body.extend(["", head + _comment(rl.get("note"))])
        regs = rl["regions"]
        for rid in ["main"] + sorted(r for r in regs if r != "main"):
            reg = regs[rid]
            region = region_name(room, rid)
            lines = []
            for name, dst, ir in by_src.get(region, []):
                if name in edges:
                    d, ov = edges[name], doc.get("edges", {}).get(name, {})
                    dst_rid = members[d["dst"]].get(name + "@in", "main")
                    comment = _comment(
                        _fault_comment(faults, name),
                        "?" if ov.get("unsure") else "",
                        _edge_comment(world, doc, d, dst_rid),
                        _expert_note(ov.get("req")),
                        ov.get("note"),
                    )
                else:
                    c = next(c for c in rl.get("conns", []) if connection_name(room, c) == name)
                    comment = _comment(
                        _fault_comment(faults, name),
                        "?" if c.get("unsure") else "",
                        "conn -> " + _region_title(doc, room, c["to"]),
                        _expert_note(c.get("req")),
                        c.get("note"),
                    )
                lines.append(entrance(name, region, dst, ir, comment))
            landings = [
                world["room_label"].get(e["src"], e["src"])
                for e in world["edges"]
                if e["dst"] == room and e["src"] != room and members[room].get(e["name"] + "@in", "main") == rid
            ]
            if landings:
                lines.append("#   <- " + ", ".join(dict.fromkeys(landings)))
            here = sorted(
                n for n, rooms in placed_rooms.items() if rooms[0] == room and members[room].get(n, "main") == rid
            )
            for name in here:
                ch = doc.get("checks", {}).get(name, {})
                others = [world["room_label"].get(r, r) for r in placed_rooms[name][1:]]
                comment = _comment(
                    _fault_comment(faults, name),
                    "?" if ch.get("unsure") else "",
                    "also in %s: any of them counts" % ", ".join(others) if others else "",
                    _expert_note(ch.get("req")),
                    ch.get("note"),
                )
                lines.extend(location(name, comment))
            title = "# region %s" % reg.get("name", rid)
            if reg.get("boss"):
                title += "   [ARENA: %s]" % FIGHTS.get(reg["boss"], {}).get("name", reg["boss"])
            if room == start_room and rid == start_rid:
                title += "   [START]"
            if lines or reg.get("boss") or reg.get("note") or (room == start_room and rid == start_rid):
                body.append(title + _comment(reg.get("note")))
                body.extend(lines)
    unplaced = sorted(n for n in world["locations"] if not placed_rooms.get(n))
    if unplaced:
        body.extend(["", "# --- Unplaced locations: they stand for the room or the area of the data"])
        for name in unplaced:
            v, ch = world["locations"][name], doc.get("checks", {}).get(name, {})
            comment = _comment(
                _fault_comment(faults, name),
                v.get("room") or "area %s" % v.get("area"),
                _expert_note(ch.get("req")),
                ch.get("note"),
            )
            body.extend(location(name, comment))
    constants = "\n".join(_constants(index, doc))
    text = constants + "\n" + "\n".join(body)
    used = [c for c in RULE_CLASSES if re.search(r"\b%s\(" % c, text)]
    options = sorted(
        set(re.findall(r"OptionFilter\((\w+),", text)) | ({DISKS_OPTION} if "FromOption(" in text else set())
    )
    L = [
        '"""%s' % GENERATED_HEADER,
        '"""',
        "from rule_builder.field_resolvers import FromOption",
        "from rule_builder.options import OptionFilter",
        "from rule_builder.rules import %s" % ", ".join(used),
        "",
        "from ..options import %s" % ", ".join(options),
        "from .builder import BossRequirement, Edge, Spot",
        "",
        constants,
        "",
        "ENTRANCES = {}",
        "LOCATIONS = {}",
    ]
    L.extend(body)
    return "\n".join(L) + "\n"


def _stub_module(errors) -> str:
    """A rules.py with nothing but its errors, for a document the exporter cannot walk."""
    L = [
        '"""%s' % GENERATED_HEADER,
        '"""',
        "from .builder import Edge, Spot  # noqa: F401",
        "",
        "ERRORS = [\n    %s,\n]" % ",\n    ".join(_py_str(e) for e in errors),
        "COUNTED_ITEMS = []",
        "BOSS_ARENAS = {}",
        'START = ""',
        "REGIONS = []",
        "EVENTS = {}",
        "ENTRANCES = {}",
        "LOCATIONS = {}",
    ]
    return "\n".join(L) + "\n"


def export_rules_json(world, doc, tier=TIER, errors=()) -> dict:
    """The generated logic/rules.json: the rules serialized as the Rule Builder does, by room."""
    try:
        index = _rules_index(world, doc, tier, errors)
    except Exception as e:  # noqa: BLE001
        return {
            "generated": JSON_NOTICE,
            "game": GAME,
            "tier": tier,
            "errors": list(errors) + ["the exporter failed: %s: %s" % (type(e).__name__, e)],
            "rooms": {},
        }
    gates, events = index["gates"], index["events"]
    out = {
        "generated": JSON_NOTICE,
        "game": GAME,
        "tier": tier,
        "errors": index["errors"],
        "start": index["start"],
        "regions": index["regions"],
        "events": dict(e for anchored in events.values() for e in anchored),
        "boss_arenas": index["arenas"],
        "counted_items": index["counted"],
        "rooms": {},
        "unplaced": {},
    }
    for room in world["rooms"]:
        out["rooms"][room] = {"label": world["room_label"][room], "entrances": {}, "locations": {}}
    for name, src, dst, ir in index["entrances"]:
        room = (dst if src == MENU else src).split("/")[0]
        out["rooms"][room]["entrances"][name] = {"from": src, "to": dst, "rule": ir_to_dict(ir, gates)}
    for name, (parent, ir) in index["locations"].items():
        placed = [room for room, _ in check_placements(world, doc, name)]
        target = out["rooms"][placed[0]]["locations"] if placed else out["unplaced"]
        target[name] = {"region": parent, "rule": ir_to_dict(ir, gates)}
        for event_name, item in events.get(name, []):
            target[event_name] = {"region": parent, "rule": target[name]["rule"], "event": item}
    return out


def write_generated(world, doc, folder, errors=()) -> None:
    """Writes logic/rules.py and logic/rules.json next to the document, errors of the document
    included; a module that would not even compile is not written (SyntaxError)."""
    text = export_rules_py(world, doc, errors=errors)
    compile(text, "rules.py", "exec")
    (folder / "rules.py").write_text(text, encoding="utf-8", newline="\n")
    with open(folder / "rules.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(export_rules_json(world, doc, errors=errors), f, ensure_ascii=False, indent=1)
        f.write("\n")
