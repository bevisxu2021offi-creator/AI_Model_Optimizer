"""V3.6 0B rules 3–5, checked on every run: layers, size limits (old excesses may only shrink), and no dead code.

The exceptions live in one place, the table at the end of docs/ARCHITECTURE.md.
"""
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
        found["文件行数", name] = int(count)
    for item in numbers["long_functions"]:
        path, name, count = re.fullmatch(r"(.+):\d+ (\S+) \((\d+)\)", item).groups()
        found["函数行数", f"{path} {name}"] = int(count)
    for item in numbers["complex_functions"]:
        path, name, count = re.fullmatch(r"(.+?):\d+:\d+: C901 `(\S+)` is too complex \((\d+) > \d+\)", item).groups()
        found["圈复杂度", f"{path} {name}"] = int(count)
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
                and not re.search(r"unused method '(do_OPTIONS|do_GET|do_POST|log_message)'", line)]
    assert findings == []
