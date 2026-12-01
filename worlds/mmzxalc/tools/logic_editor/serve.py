#!/usr/bin/env python3
"""Local server of the visual logic editor.

Serves the interface in this folder, the room renders, the world data and the
document logic/logic.json; every save regenerates logic/rules.py and logic/rules.json,
errors included (the world refuses to generate while there are any), and returns the
validation report. Standard library only.

Usage (from the apworld root):
    python tools/logic_editor/serve.py [--port N] [--no-browser] [--renders DIR] [--gimmicks FILE]

API (JSON):
    GET  /api/world      rooms, locations, edges, gimmicks, atoms, boss roster
    GET  /api/logic      current document, or an empty skeleton
    GET  /api/rules      the generated rules.py
    POST /api/logic      save; the response is the validation report
    POST /api/validate   validate without saving
    POST /api/reload     reread the data tables and the gimmicks
    GET  /renders/<room>.png
"""

import argparse
import importlib.util
import json
import struct
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # apworld root
STATIC = Path(__file__).resolve().parent
RENDERS = STATIC / "local" / "renders"              # 1:1 renders, not in git; --renders
GIMMICKS = STATIC / "data" / "gimmicks.json"        # named gimmicks; --gimmicks
LOGIC_DIR = ROOT / "logic"
LOGIC_JSON = LOGIC_DIR / "logic.json"
RULES_PY = LOGIC_DIR / "rules.py"


def _load_logic_format():
    """Load logic/document.py by path.

    Putting the package on sys.path would shadow the venv with its vendored packages.
    """
    spec = importlib.util.spec_from_file_location("mmzxalc_logic_document", ROOT / "logic" / "document.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


F = _load_logic_format()


def load_data():
    """The data package, read again from disk on every call."""
    name, path = "mmzxalc_data_editor", ROOT / "data"
    for cached in [m for m in sys.modules if m == name or m.startswith(name + ".")]:
        del sys.modules[cached]
    spec = importlib.util.spec_from_file_location(name, path / "__init__.py", submodule_search_locations=[str(path)])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def png_size(path: Path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return [w, h]


def load_gimmicks(rooms):
    """{room: [{name, kind, sub, role, mod, pos, layer}]} from gimmicks.json.

    Doors are not included. Without the file the editor works without the layer.
    """
    out = {r: [] for r in rooms}
    if not GIMMICKS.exists():
        print("[serve] no gimmicks: missing %s" % GIMMICKS)
        return out
    data = json.load(open(GIMMICKS, encoding="utf-8"))
    for room, items in data.items():
        if room in out:
            out[room] = items
    return out


class WorldCache:
    def __init__(self):
        self.lock = threading.Lock()
        self.D = None
        self.world = None
        self.payload = None

    def get(self):
        with self.lock:
            if self.payload is None:
                self.build()
            return self.D, self.world, self.payload

    def build(self):
        D = load_data()
        world = F.build_world(D)
        rooms = {}
        for r in world["rooms"]:
            p = RENDERS / (r + ".png")
            # the data knows every room's size, so a missing render still gets a canvas of the right size
            rooms[r] = {"label": world["room_label"][r], "area": r[:1],
                        "size": (png_size(p) if p.exists() else None) or world["room_size"][r],
                        "level": D.ROOMS[r].level if r in D.ROOMS else None, "render": p.exists()}
        gate_edges = {}
        for e in world["edges"]:
            if e.get("gate") is not None:
                gate_edges.setdefault(str(e["gate"]), []).append(e["name"])
        unavailable = sorted(F.unavailable_atoms(D))
        self.D, self.world = D, world
        self.payload = {
            "unavailable_atoms": unavailable,
            "rooms": rooms,
            "room_order": world["rooms"],
            "locations": world["locations"],
            "edges": world["edges"],
            "gimmicks": load_gimmicks(world["rooms"]),
            "atoms": F.atom_catalog(exclude=unavailable, gates=world["gates"]),
            "tiers": F.TIERS,
            "areas": world["areas"],
            "transport": world["transport"],
            "start_room": world["start"]["room"],
            "start": world["start"],
            "transport_access": world["transport_access"],
            "gates": world["gates"],
            "gate_edges": gate_edges,
            # roster for the arena tag, mini-bosses included; the requirement is the world's
            "bosses": [{"id": b, "name": v["name"] + (" (mini-boss)" if b in F.MINIBOSSES else ""), "room": v["room"],
                        "room_label": world["room_label"].get(v["room"], v["room"])}
                       for b, v in F.FIGHTS.items()],
        }


CACHE = WorldCache()
SAVE_LOCK = threading.Lock()


def save_document(doc):
    D, world, payload = CACHE.get()
    doc = F.normalize_logic(doc, world)
    report = F.validate(world, doc, payload["unavailable_atoms"])
    with SAVE_LOCK:
        LOGIC_DIR.mkdir(parents=True, exist_ok=True)
        F.save_logic(LOGIC_JSON, doc)
        try:
            F.write_generated(world, doc, LOGIC_DIR, report["errors"])
            report["generated"] = True
        except SyntaxError as e:
            report["errors"].append("the generated rules.py does not compile and was not written: %s" % e)
            report["generated"] = False
    report["saved"] = True
    return report


class Handler(BaseHTTPRequestHandler):
    server_version = "mmzxalc-logic-editor/1"

    def log_message(self, fmt, *args):
        if self.path.startswith("/renders/"):
            return
        sys.stderr.write("[serve] %s\n" % (fmt % args))

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        try:
            if path in ("/", "/index.html"):
                return self._static("index.html", "text/html; charset=utf-8")
            if path == "/style.css":
                return self._static("style.css", "text/css; charset=utf-8")
            if path.startswith("/js/"):
                name = path[len("/js/"):]
                if "/" in name or ".." in name or not name.endswith(".js"):
                    return self._send(404, {"error": "not found"})
                return self._static("js/" + name, "text/javascript; charset=utf-8")
            if path == "/api/world":
                return self._send(200, CACHE.get()[2])
            if path == "/api/logic":
                _, world, _ = CACHE.get()
                return self._send(200, F.load_logic(LOGIC_JSON, world))
            if path == "/api/rules":
                return self._send(200, RULES_PY.read_text(encoding="utf-8") if RULES_PY.exists() else "",
                                  "text/plain; charset=utf-8")
            if path.startswith("/renders/"):
                name = path[len("/renders/"):]
                if "/" in name or ".." in name or not name.endswith(".png"):
                    return self._send(404, {"error": "not found"})
                p = RENDERS / name
                if not p.exists():
                    return self._send(404, {"error": "render not found"})
                return self._send(200, p.read_bytes(), "image/png")
            return self._send(404, {"error": "not found"})
        except Exception as ex:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            return self._send(500, {"error": str(ex)})

    def _static(self, name, ctype):
        p = STATIC / name
        if not p.exists():
            return self._send(404, "missing %s" % name, "text/plain; charset=utf-8")
        return self._send(200, p.read_bytes(), ctype)

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        try:
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n) if n else b"{}"
            doc = json.loads(raw.decode("utf-8"))
            if path == "/api/logic":
                return self._send(200, save_document(doc))
            if path == "/api/validate":
                _, world, payload = CACHE.get()
                doc = F.normalize_logic(doc, world)
                return self._send(200, F.validate(world, doc, payload["unavailable_atoms"]))
            if path == "/api/reload":
                CACHE.payload = None
                return self._send(200, {"ok": True})
            return self._send(404, {"error": "not found"})
        except Exception as ex:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            return self._send(500, {"error": str(ex)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--renders", default=None,
                    help="folder with the 1:1 renders <room>.png (default tools/logic_editor/local/renders)")
    ap.add_argument("--gimmicks", default=None,
                    help="JSON of named gimmicks (default tools/logic_editor/data/gimmicks.json)")
    a = ap.parse_args()
    global RENDERS, GIMMICKS
    if a.renders:
        RENDERS = Path(a.renders).resolve()
    if a.gimmicks:
        GIMMICKS = Path(a.gimmicks).resolve()
    D, world, payload = CACHE.get()
    missing = [r for r, v in payload["rooms"].items() if not v["render"]]
    print("[serve] %d rooms, %d locations, %d edges; missing renders: %s" % (
        len(world["rooms"]), len(world["locations"]), len(world["edges"]), missing or "none"))
    if missing:
        print("[serve] renders in %s (see README: they are game graphics, rendered from YOUR ROM; not in the repo)"
              % RENDERS)
    print("[serve] document: %s (%s)" % (LOGIC_JSON, "exists" if LOGIC_JSON.exists() else "new"))
    url = "http://127.0.0.1:%d/" % a.port
    print("[serve] " + url + "  (Ctrl+C to stop)")
    httpd = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    if not a.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
