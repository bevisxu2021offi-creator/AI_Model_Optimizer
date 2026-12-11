"""V3.6 0B rules 3–5, checked on every run: layers, size limits (old excesses may only shrink), no dead code, and
no model names in code (D4: vendor facts and special cases belong in data files with their sources).

The exceptions live in one place, the table at the end of docs/ARCHITECTURE.md.
"""
import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import health  # noqa: E402

UI = ("app.py", "views/", "src/ui/", "src/pages/", "src/frame.py", "src/product_ui.py", "src/i18n.py", "src/hosting.py")
SQL = re.compile(r"\.(execute|executemany|executescript)\(|read_sql_query\(")


def exceptions():
    """{(kind, place): number} from the table in docs/ARCHITECTURE.md."""
    text = (ROOT / "docs/ARCHITECTURE.md").read_text(encoding="utf-8").split("## 大小上限和例外")[1]
    rows = re.findall(r"^\| (文件行数|函数行数|圈复杂度|界面里的 SQL) \| ([^|]+?) \| (\d+) \|", text, re.M)
    return {(kind, place): int(number) for kind, place, number in rows}


def measured():
    """{(kind, place): number} for everything over its limit now, plus SQL in the interface layer."""
    numbers = health.measure(with_duplication=False)
    found = {}
    for item in numbers["oversize_files"]:
        name, count = re.fullmatch(r"(.+) \((\d+)\)", item).groups()
        found["文件行数", name.replace(chr(92), "/")] = int(count)
    for item in numbers["long_functions"]:
        path, name, count = re.fullmatch(r"(.+):\d+ (\S+) \((\d+)\)", item).groups()
        found["函数行数", f"{path.replace(chr(92), '/')} {name}"] = int(count)   # Windows tools print backslashes
    for item in numbers["complex_functions"]:
        path, name, count = re.fullmatch(r"(.+?):\d+:\d+: C901 `(\S+)` is too complex \((\d+) > \d+\)", item).groups()
        found["圈复杂度", f"{path.replace(chr(92), '/')} {name}"] = int(count)
    for path in health.files([*UI], (".py",)):
        count = sum(bool(SQL.search(line)) for line in path.read_text(encoding="utf-8").splitlines())
        if count:
            found["界面里的 SQL", path.relative_to(ROOT).as_posix()] = count
    return found


def test_limits_hold_and_old_excesses_only_shrink():
    allowed, now = exceptions(), measured()
    new = {key: value for key, value in now.items() if key not in allowed}
    grown = {key: (allowed[key], value) for key, value in now.items() if key in allowed and value > allowed[key]}
    stale = {key: (allowed[key], now.get(key)) for key in allowed if now.get(key, 0) < allowed[key]}
    assert not new, f"over the limit (split it, or as a last resort add a row with a reason): {new}"
    assert not grown, f"exceptions may only shrink (table, now): {grown}"
    assert not stale, f"smaller now: lower the number in docs/ARCHITECTURE.md, or delete the row at 0: {stale}"


def test_only_the_interface_layer_uses_streamlit():
    users = [path.relative_to(ROOT).as_posix() for path in health.files(["src", "integrations", "scripts", "run.py"], (".py",))
             if re.search(r"^\s*(import streamlit|from streamlit)", path.read_text(encoding="utf-8"), re.M)]
    assert [name for name in users if not name.startswith(UI)] == []


def _model_ids():
    known = set()
    for catalog in (ROOT / "data/catalog/versions").glob("*/catalog.json"):
        for record in json.loads(catalog.read_text(encoding="utf-8"))["models"]:
            known |= {record["model_id"], *record.get("aliases", [])}
    for vendor in json.loads((ROOT / "data/catalog/sources.json").read_text(encoding="utf-8"))["vendors"].values():
        for model in vendor.get("models", []):
            known |= {model["id"], *model.get("aliases", [])}
    return known


def test_no_model_names_in_code():
    """A model ID in code is a vendor special case that a catalog update cannot see. Put it in data/catalog/*.json
    (with its source) and read it from there."""
    known, found = _model_ids(), []
    for path in health.files(["src", "views", "integrations", "app.py", "run.py"], (".py",)):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and node.value in known:
                found.append(f"{path.relative_to(ROOT).as_posix()}:{node.lineno} {node.value}")
    for path in (ROOT / "extensions/chrome").glob("*.js"):
        if path.name != "shared_data.js":  # generated from the data files
            found += [f"extensions/chrome/{path.name} {quoted}" for quoted in
                      re.findall(r"[\"'`]([\w.\-]+)[\"'`]", path.read_text(encoding="utf-8")) if quoted in known]
    assert found == []


def _text_io_without_encoding(tree):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or {k.arg for k in node.keywords} & {"encoding", None}:
            continue
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
        if name in ("read_text", "write_text"):
            yield node.lineno
        elif name == "open" and not (isinstance(func, ast.Attribute) and node.args
                                     and not (isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str))):
            # builtin open(path, mode) or Path.open(mode); x.open(member) on an archive or image takes no encoding
            # open(path, mode) or Path.open(mode): binary modes take no encoding
            modes = [a.value for a in node.args[:2] if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            modes += [k.value.value for k in node.keywords if k.arg == "mode" and isinstance(k.value, ast.Constant)]
            if not any("b" in mode for mode in modes if len(mode) <= 3):
                yield node.lineno


def test_text_files_are_read_and_written_as_utf8():
    """Without encoding=, Windows reads and writes text in its local code page (cp1252), which broke 160 tests on
    the first Windows CI run and would break the same things for Windows users."""
    found = [f"{path.relative_to(ROOT).as_posix()}:{line}"
             for path in health.files(["src", "views", "scripts", "integrations", "tests", "app.py", "run.py"], (".py",))
             for line in _text_io_without_encoding(ast.parse(path.read_text(encoding="utf-8")))]
    assert found == []


def test_no_unused_code():
    """vulture over the product, counting tests, experiments and QA scripts as users. Streamlit session attributes
    (st.session_state.x = ...) and the methods http.server calls by name are not dead."""
    if not shutil.which("vulture") and subprocess.run([sys.executable, "-m", "vulture", "--version"],
                                                        capture_output=True).returncode:
        pytest.skip("vulture is in requirements-dev.txt")
    result = subprocess.run([sys.executable, "-m", "vulture", *health.PRODUCT, "tests", "experiments", "QA",
                             "--min-confidence", "60", "--exclude", "archive,extensions"],
                            cwd=ROOT, capture_output=True, text=True)
    product = tuple(f"{root}" for root in health.PRODUCT)
    findings = [line for line in result.stdout.splitlines()
                if line.startswith(product) and "unused attribute" not in line
                and not re.search(r"unused method '(do_OPTIONS|do_GET|do_POST|log_message|handle_error)'", line)]
    assert findings == []
