"""Rules of the project that are easy to break by accident."""
import ast
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import campus_data as data

ROOT = Path(__file__).parent.parent
BACKEND, SCRIPTS = ROOT / "backend", ROOT / "frontend" / "js"


def imports(file):
    tree = ast.parse(file.read_text(encoding="utf-8"))
    return ({alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
            | {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)})


def test_search_algorithms_are_hand_written():
    """heapq and deque are plain containers. No library that knows about graphs is used."""
    assert imports(BACKEND / "algorithms.py") == {"heapq", "math", "collections", "campus_data"}


def test_modules_depend_in_one_direction():
    """Data knows nothing of searching, and only the API file knows about the web."""
    ours = {file.stem for file in BACKEND.glob("*.py")}
    assert not imports(BACKEND / "campus_data.py") & ours
    for file in BACKEND.glob("*.py"):
        if file.stem != "app":
            assert not imports(file) & {"flask", "flask_cors", "app"}, file.name


def test_the_ai_helper_has_no_access_to_routes_or_hours():
    """It may name a building or an algorithm. Everything else comes from our own code."""
    source = (BACKEND / "llm.py").read_text(encoding="utf-8")
    assert re.findall(r"^from (?:algorithms|campus_data) import (.*)$", source, re.M) == ["ALGORITHMS", "BUILDINGS"]


def test_the_page_never_sees_the_key():
    for file in (ROOT / "frontend").rglob("*.*"):
        if file.suffix in (".js", ".html", ".css"):
            text = file.read_text(encoding="utf-8")
            assert "API_KEY" not in text and "googleapis" not in text, file.name
    assert ".env" in (ROOT / ".gitignore").read_text(encoding="utf-8").split()


def test_page_has_every_text_it_asks_for():
    source = (SCRIPTS / "i18n.js").read_text(encoding="utf-8")
    known = {quoted or plain for quoted, plain in re.findall(r"^    (?:'([^']+)'|(\w+)): \[", source, re.M)}
    asked = set(re.findall(r'data-t(?:-label)?="([^"]+)"', (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")))
    for file in SCRIPTS.glob("*.js"):
        asked |= set(re.findall(r"\bt\('([^']+)'", file.read_text(encoding="utf-8")))
    asked |= {f"need_{need}" for need in data.FACILITIES}
    asked |= {f"type_{facts['type']}" for facts in data.BUILDINGS.values()}
    asked |= {f"{start}_{name}" for start in ("hint", "why", "list") for name in ("BFS", "DFS", "UCS", "A*")}
    assert asked <= known, asked - known


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js is not installed. The app does not need it.")
def test_share_link_opens_the_same_trip():
    script = """
        globalThis.localStorage = { getItem: () => null };
        const { readLink, tripQuery } = await import(%s);
        const campus = %s;
        const names = ['A*', 'UCS', 'BFS', 'DFS'];
        const trip = { stops: ['Main Hostel', 'Library', 'Canteen'], algorithm: 'BFS', prefer: 'fastest',
                       blocked: new Set(['Main Gate|Admin Block']) };
        const show = link => ({ ...link, blocked: [...link.blocked] });
        console.log(JSON.stringify([
            show(readLink('?' + tripQuery(trip), campus, names)),
            show(readLink('?start=<b>&via=Mars&goal=Library&algo=X&prefer=step-free&blocked=A|B&at=Moon', campus, names)),
        ]));
    """ % (json.dumps((SCRIPTS / "trip.js").as_uri()),
           json.dumps({"nodes": list(data.BUILDINGS), "has_steps": False,
                       "paths": [{"from": path[0], "to": path[1]} for path in data.PATHS]}))
    done = subprocess.run(["node", "--input-type=module"], input=script, capture_output=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    same, strange = json.loads(done.stdout)
    assert same == {"at": "", "stops": ["Main Hostel", "Library", "Canteen"], "algorithm": "BFS", "prefer": "fastest",
                    "blocked": ["Main Gate|Admin Block"]}
    assert strange == {"at": "", "stops": ["", "Library"], "algorithm": "A*", "prefer": "shortest", "blocked": []}
