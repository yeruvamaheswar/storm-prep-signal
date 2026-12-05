"""Agent rules that used to live only as prose in docs/agents/working-rules.md and AGENTS.md.

Each test enforces one rule. Each failure message names the fix. No network.
"""
import ast
import json
import re
import subprocess
from dataclasses import fields
from pathlib import Path

from server.engine import contracts

ROOT = Path(__file__).resolve().parent.parent
FIELDS_SNAPSHOT = ROOT / "tests" / "fixtures" / "contract_fields.json"


def python_files():
    files = list((ROOT / "server").rglob("*.py")) + list((ROOT / "scripts").glob("*.py"))
    return sorted(p for p in files if "__pycache__" not in p.parts)


def rel(path):
    return path.relative_to(ROOT).as_posix()


# --- Dependencies -------------------------------------------------------------------------

# The core set plus the backend set in CONSTRAINTS.md "Backend". A new one is its own gap.
ALLOWED_PYTHON_DEPS = {"requests", "python-dotenv", "pytest", "fastapi", "uvicorn", "httpx2"}


def test_python_dependencies_stay_on_the_allowed_list():
    lines = (ROOT / "requirements.txt").read_text().splitlines()
    names = {re.split(r"[=<>~!\[ ]", line.strip(), maxsplit=1)[0].lower()
             for line in lines if line.strip() and not line.strip().startswith("#")}
    extra = sorted(names - ALLOWED_PYTHON_DEPS)
    assert not extra, (
        f"requirements.txt adds {extra}. Remove it from requirements.txt. A new dependency is "
        "its own gap: update CONSTRAINTS.md 'Backend' and ALLOWED_PYTHON_DEPS in "
        "tests/test_agent_rules.py in that gap's PR.")


# --- Secrets ------------------------------------------------------------------------------

def test_env_files_and_var_are_never_tracked():
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True,
                             check=True).stdout.splitlines()
    bad = [p for p in tracked
           if p.startswith("var/") or (Path(p).name.startswith(".env") and Path(p).name != ".env.example")]
    assert not bad, (f"Secret or generated files are tracked: {bad}. Run `git rm --cached <path>` "
                     "and keep secrets only in an untracked .env.")
    ignored = (ROOT / ".gitignore").read_text().splitlines()
    missing = [entry for entry in (".env", "var/") if entry not in ignored]
    assert not missing, f".gitignore lost {missing}. Add the line(s) back to .gitignore."


# --- Contracts ----------------------------------------------------------------------------

def contract_classes():
    return {name: cls for name, cls in vars(contracts).items()
            if isinstance(cls, type) and cls.__module__ == contracts.__name__
            and hasattr(cls, "__dataclass_fields__")}


def test_contract_shapes_are_defined_only_in_contracts_py():
    names = set(contract_classes())
    copies = []
    for path in python_files():
        if rel(path) == "server/engine/contracts.py":
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ClassDef) and node.name in names:
                copies.append(f"{rel(path)}:{node.lineno} class {node.name}")
    assert not copies, (f"Second copy of a contract shape: {copies}. Delete it and use "
                        "`from server.engine.contracts import <Name>`.")


def test_contract_fields_are_never_renamed_or_removed():
    recorded = json.loads(FIELDS_SNAPSHOT.read_text())
    current = {name: [f.name for f in fields(cls)] for name, cls in contract_classes().items()}
    lost = [f"{shape}.{field}" for shape, names in recorded.items()
            for field in names if field not in current.get(shape, [])]
    assert not lost, (f"Contract fields renamed or removed: {lost}. Restore them in "
                      "server/engine/contracts.py. Fields may be added, never renamed or removed.")
    new = [f"{shape}.{field}" for shape, names in current.items()
           for field in names if field not in recorded.get(shape, [])]
    assert not new, (f"New contract fields not recorded: {new}. Add them to "
                     "tests/fixtures/contract_fields.json so later renames are caught.")


# --- Network calls ------------------------------------------------------------------------

HTTP_VERBS = {"get", "post", "put", "patch", "delete", "head", "request"}


def is_http_call_target(node):
    # requests.get / httpx.post / urllib.request.urlopen
    if isinstance(node, ast.Attribute):
        base = ast.unparse(node.value)
        if base in ("requests", "httpx") and node.attr in HTTP_VERBS:
            return True
        if node.attr == "urlopen":
            return True
    return isinstance(node, ast.Name) and node.id == "urlopen"


def http_aliases(func):
    # Local names bound to an HTTP function, e.g. `get = http_get or requests.get`.
    aliases = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Assign) and any(
                is_http_call_target(sub) for sub in ast.walk(node.value)):
            aliases |= {t.id for t in node.targets if isinstance(t, ast.Name)}
    return aliases


def test_every_network_call_has_a_timeout():
    missing = []
    for path in python_files():
        tree = ast.parse(path.read_text())
        scopes = [tree] + [n for n in ast.walk(tree)
                           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for scope in scopes:
            aliases = http_aliases(scope)
            for node in ast.walk(scope):
                if not isinstance(node, ast.Call):
                    continue
                target = node.func
                http = is_http_call_target(target) or (
                    isinstance(target, ast.Name) and target.id in aliases)
                passes_kwargs = any(k.arg is None for k in node.keywords)
                if http and not passes_kwargs and "timeout" not in {k.arg for k in node.keywords}:
                    missing.append(f"{rel(path)}:{node.lineno} {ast.unparse(target)}(...)")
    missing = sorted(set(missing))
    assert not missing, (f"Network call without a timeout: {missing}. Pass `timeout=` "
                         "(read FETCH_TIMEOUT_S like server/api/homes.py does).")


# --- Pure engine functions ----------------------------------------------------------------

# compute_risk and allocate: no files, no clock, no network, no env, no randomness.
PURE_MODULES = ["server/engine/risk.py", "server/engine/controller.py"]
PURE_IMPORTS = {"math", "dataclasses", "server.engine.contracts", "server.engine.fleet"}
IMPURE_NAMES = {"open", "print", "input", "requests", "httpx", "urllib", "socket", "time",
                "datetime", "os", "random", "Path", "subprocess"}


def impure_uses(node):
    hits = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and sub.id in IMPURE_NAMES:
            hits.append((sub.lineno, sub.id))
    return hits


def test_compute_risk_and_allocate_stay_pure():
    problems = []
    imported_from_fleet = set()
    for name in PURE_MODULES:
        tree = ast.parse((ROOT / name).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                problems += [f"{name}:{node.lineno} import {a.name}" for a in node.names
                             if a.name not in PURE_IMPORTS]
            elif isinstance(node, ast.ImportFrom):
                if node.module not in PURE_IMPORTS:
                    problems.append(f"{name}:{node.lineno} from {node.module} import ...")
                if node.module == "server.engine.fleet":
                    imported_from_fleet |= {a.name for a in node.names}
        problems += [f"{name}:{line} uses {ident}" for line, ident in impure_uses(tree)]
    # The fleet helpers allocate calls must be pure too, even though fleet.py also does I/O.
    fleet_tree = ast.parse((ROOT / "server/engine/fleet.py").read_text())
    for node in fleet_tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in imported_from_fleet:
            problems += [f"server/engine/fleet.py:{line} {node.name} uses {ident}"
                         for line, ident in impure_uses(node)]
    assert not problems, (f"compute_risk / allocate must stay pure (no files, clock, network, env, "
                          f"randomness): {problems}. Move the I/O to the caller (loop.py or "
                          "orchestration.py) and pass the value in as an argument.")


# --- Agent docs ---------------------------------------------------------------------------

def test_agent_docs_index_lists_every_file_and_only_real_files():
    index = (ROOT / "docs" / "agents" / "index.md").read_text()
    listed = set(re.findall(r"^\| `([^`]+)`", index, flags=re.MULTILINE))
    on_disk = {p.relative_to(ROOT / "docs" / "agents").as_posix()
               for p in (ROOT / "docs" / "agents").rglob("*.md")} - {"index.md"}
    unlisted = sorted(on_disk - listed)
    assert not unlisted, (f"docs/agents/index.md has no row for {unlisted}. Add a row: "
                          "| `<file>` | <when to open it> |")
    dead = sorted(listed - on_disk)
    assert not dead, f"docs/agents/index.md lists missing files {dead}. Remove the row or restore the file."


# A person reads docs/humans/ pages in about a minute: 250 words at a slow reading pace.
HUMAN_DOC_WORDS = 250
# Pages already over the cap when this check landed. Each may only shrink. Remove a row once
# the page fits under HUMAN_DOC_WORDS.
HUMAN_DOC_OVER_CAP = {
    "grid-flow.md": 276, "epics.md": 308, "policy-intent.md": 311, "backend.md": 418,
    "judges.md": 838,
}


def test_human_docs_read_in_about_a_minute():
    too_long = []
    for path in sorted((ROOT / "docs" / "humans").glob("*.md")):
        words = len(path.read_text().split())
        cap = HUMAN_DOC_OVER_CAP.get(path.name, HUMAN_DOC_WORDS)
        if words > cap:
            too_long.append(f"{path.name}: {words} words (cap {cap})")
    assert not too_long, (f"docs/humans/ pages too long: {too_long}. Move the detail to "
                          "docs/agents/<topic>.md and leave a one-line pointer.")


def test_no_two_agent_or_human_docs_are_identical():
    seen, copies = {}, []
    for path in sorted(ROOT.glob("docs/**/*.md")) + [ROOT / "AGENTS.md", ROOT / "CONSTRAINTS.md"]:
        body = path.read_bytes()
        if body in seen:
            copies.append(f"{rel(path)} == {seen[body]}")
        seen.setdefault(body, rel(path))
    assert not copies, (f"Identical docs: {copies}. A fact has one home: replace one file's "
                        "body with a one-line pointer to the first.")
