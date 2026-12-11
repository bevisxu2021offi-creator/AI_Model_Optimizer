"""Code health numbers reported at the end of every V3.6 stage (prompt section 0B, rule 8).

    python scripts/health.py            # table on stdout
    python scripts/health.py --json     # the same numbers as JSON

Counts product code (src/, app.py, run.py, views/, scripts/, integrations/, extensions/chrome/*.js) and test code
separately. Generated files are left out. Duplication comes from jscpd (needs `npx`; reported as null without it).
"""
import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED = {"extensions/chrome/shared_data.js"}
PRODUCT = ["src", "app.py", "run.py", "views", "scripts", "integrations", "extensions/chrome"]
FILE_LIMIT, FUNCTION_LIMIT, COMPLEXITY_LIMIT = 400, 60, 10


def files(roots, suffixes=(".py", ".js")):
    found = []
    for root in roots:
        path = ROOT / root
        candidates = [path] if path.is_file() else sorted(path.rglob("*")) if path.is_dir() else []
        for item in candidates:
            name = item.relative_to(ROOT).as_posix()
            if item.suffix in suffixes and name not in GENERATED and "node_modules" not in name:
                found.append(item)
    return found


def lines(path):
    return len(path.read_text(encoding="utf-8", errors="replace").splitlines())


def long_functions(paths):
    """Python functions longer than FUNCTION_LIMIT lines (JavaScript is not parsed here)."""
    out = []
    for path in paths:
        if path.suffix != ".py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = node.end_lineno - node.lineno + 1
                if length > FUNCTION_LIMIT:
                    out.append(f"{path.relative_to(ROOT).as_posix()}:{node.lineno} {node.name} ({length})")
    return out


def complex_functions():
    result = subprocess.run([sys.executable, "-m", "ruff", "check", "--select", "C901", "--output-format", "concise",
                             "--config", f"lint.mccabe.max-complexity={COMPLEXITY_LIMIT}", "--exclude", "archive,tests",
                             *PRODUCT], cwd=ROOT, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if " C901 " in line]


def duplication():
    """Percentage of duplicated lines in product code, from jscpd; None when npx is missing."""
    if not shutil.which("npx"):
        return None
    with tempfile.TemporaryDirectory() as out:
        targets = [root for root in PRODUCT if (ROOT / root).exists()]
        subprocess.run(["npx", "-y", "jscpd@4", "--silent", "--reporters", "json", "--output", out,
                        "--ignore", ",".join(f"**/{Path(name).name}" for name in GENERATED), *targets],
                       cwd=ROOT, capture_output=True, text=True)
        report = Path(out) / "jscpd-report.json"
        if not report.exists():
            return None
        return round(json.loads(report.read_text(encoding="utf-8"))["statistics"]["total"]["percentage"], 2)


def test_count():
    result = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                            cwd=ROOT, capture_output=True, text=True)
    match = re.search(r"(\d+) tests? collected", result.stdout)
    return int(match.group(1)) if match else None


def measure(with_duplication=True):
    product, tests = files(PRODUCT), files(["tests"], (".py",))
    sizes = {path.relative_to(ROOT).as_posix(): lines(path) for path in product}
    return {
        "product_lines": sum(sizes.values()),
        "test_lines": sum(lines(path) for path in tests),
        "oversize_files": sorted(f"{name} ({count})" for name, count in sizes.items() if count > FILE_LIMIT),
        "long_functions": long_functions(product),
        "complex_functions": complex_functions(),
        "duplication_percent": duplication() if with_duplication else None,
        "tests": test_count(),
    }


def table(numbers):
    rows = [("产品代码行数（不含生成文件）", numbers["product_lines"]),
            ("测试代码行数", numbers["test_lines"]),
            (f"超过 {FILE_LIMIT} 行的文件", len(numbers["oversize_files"])),
            (f"超过 {FUNCTION_LIMIT} 行的 Python 函数", len(numbers["long_functions"])),
            (f"圈复杂度超过 {COMPLEXITY_LIMIT} 的函数", len(numbers["complex_functions"])),
            ("重复代码比例（jscpd）", "未测" if numbers["duplication_percent"] is None
             else f"{numbers['duplication_percent']}%"),
            ("测试数量", numbers["tests"])]
    return "| 指标 | 数值 |\n|---|---|\n" + "\n".join(f"| {name} | {value} |" for name, value in rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--no-duplication", action="store_true", help="skip jscpd (it downloads through npx)")
    args = parser.parse_args()
    numbers = measure(not args.no_duplication)
    print(json.dumps(numbers, ensure_ascii=False, indent=2) if args.json else table(numbers))


if __name__ == "__main__":
    main()
