"""`python run.py catalog update`: read the official pages again and prepare an update for the user to review.

    1. Fetch the official pages (data/catalog/sources.json) into <state>/pending/<id>/snapshot/, or copy a given
       snapshot folder (--from-snapshot, used by the tests and for offline review).
    2. Parse them with each vendor's parser. A parser that no longer understands its page marks that vendor's
       models needs_review: they stay out of the current catalog. When a vendor's pages could not be fetched at
       all, its models are carried over from the catalog in use, with a note, instead of disappearing.
    3. Fetch the aggregator lists (OpenRouter, LiteLLM) and cross-check: price conflicts and models seen there
       but not in the catalog are listed; neither changes the catalog (the official page wins).
    4. Diff against the catalog in use and write catalog.json, review.json, diff.json and diff.md to the pending
       folder. Nothing takes effect until the user clicks Apply in Settings (or runs `catalog apply`).

Without a network the update stops before writing anything and says which bundled snapshot is in use.
"""
import json
import shutil
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
from pathlib import Path

from src.catalog import build, discovery, fetch, schema, store

CADENCES = ("Off", "Weekly")
WEEK = 7 * 86400


def _vendor_keys(config):
    return {vendor["provider"]: key for key, vendor in config["vendors"].items()}


def _pending_folder(day):
    base = store.state_dir() / "pending"
    name, n = day, 2
    while (base / name).exists() or (store.state_dir() / "applied" / name).exists():
        name, n = f"{day}-{n}", n + 1
    return base / name


def _carry_over(records, manifest, config, active, ref):
    """Vendors whose pages failed to download keep the records of the catalog in use (if it has them)."""
    failed_vendors = {name.split("/", 1)[0] for name in manifest.get("failed", {})}
    if not failed_vendors:
        return records, []
    previous = {r["model_id"]: r for r in active["models"]}
    carried = []
    for index, record in enumerate(records):
        vendor = _vendor_keys(config).get(record["provider"])
        old = previous.get(record["model_id"])
        if vendor in failed_vendors and old is not None and old["verification"] == "verified" \
                and record["verification"] != "verified":
            kept = json.loads(json.dumps(old))
            kept["notes"] = [*kept["notes"], f"kept from {ref}: its official page could not be downloaded on "
                                             f"{manifest['fetched_at'][:10]}"]
            records[index] = kept
            carried.append(record["model_id"])
    return records, carried


def latest_bundled():
    """(ref, snapshot date) of the newest catalog shipped with the code."""
    folders = sorted(p for p in store.bundled_dir().glob("*") if (p / "catalog.json").exists())
    if not folders:
        return None, None
    payload = json.loads((folders[-1] / "catalog.json").read_text(encoding="utf-8"))
    return f"bundled/{folders[-1].name}", (payload.get("fetched_at") or "")[:10]


def run(from_snapshot=None, sources=None, lists=None, on=None, *, read_only=False):
    """Prepare a pending update. Returns a summary dict; status is "pending", "no_changes" or "offline".

    sources: a sources.json dict (default: the shipped one). lists: aggregator lists as fetched by
    discovery.fetch_lists() (default: fetch them; pass {} to skip). on: the day prices are compared on."""
    config = sources or fetch.sources()
    on = on or datetime.now(timezone.utc).date()
    if read_only:
        with TemporaryDirectory(prefix="optimizer-catalog-check-") as scratch:
            return _run(Path(scratch) / "incoming", from_snapshot, config, lists, on, read_only=True)
    return _run(store.state_dir() / "pending" / ".incoming", from_snapshot, config, lists, on, read_only=False)


def _run(scratch, from_snapshot, config, lists, on, *, read_only):
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.parent.mkdir(parents=True, exist_ok=True)
    snapshot = scratch / "snapshot"
    if from_snapshot:
        shutil.copytree(from_snapshot, snapshot)
        manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
    else:
        try:
            manifest = fetch.snapshot(snapshot)
        except Exception as error:  # noqa: BLE001 - no network at all
            manifest = {"pages": {}, "failed": {"*": {"error": f"{type(error).__name__}: {error}"}}}
    if not manifest["pages"]:
        shutil.rmtree(scratch, ignore_errors=True)
        ref, day = latest_bundled()
        return {"status": "offline", "bundled": ref, "bundled_date": day, "active": store.active_ref(),
                "errors": manifest["failed"]}
    records, failures = build.parse_snapshot(snapshot, config=config)
    problems = {r["model_id"]: schema.validate(r) for r in records if schema.validate(r)}
    for model_id, found in problems.items():  # an invalid record is never published as verified
        record = next(r for r in records if r["model_id"] == model_id)
        record["verification"] = "needs_review"
        record["notes"].append("invalid record: " + "; ".join(found))
    active_ref = store.active_ref()
    active = store.load(active_ref)
    records, carried = _carry_over(records, manifest, config, active, active_ref)
    lists = discovery.fetch_lists(config.get("user_agent")) if lists is None else lists
    conflicts, discovered = discovery.cross_check(records, lists, _vendor_keys(config), on)
    version = manifest["fetched_at"][:10]
    payload = {"version": version, "snapshot": "snapshot", "fetched_at": manifest["fetched_at"],
               "schema": list(schema.FIELDS), "models": records}
    report = store.diff(active, payload, on, conflicts)
    report.update(discovered=discovered, carried_over=carried, parser_failures=failures,
                  fetch_failures=manifest.get("failed", {}), aggregator_errors=(lists or {}).get("errors", {}),
                  base=active_ref, compared_on=on.isoformat(), fetched_at=manifest["fetched_at"])
    if read_only:
        return {"status": "checked", "diff": report}
    folder = _pending_folder(version)
    payload["version"] = folder.name
    scratch.rename(folder)
    (folder / "catalog.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "review.json").write_text(json.dumps({"version": folder.name, "parser_failures": failures,
                                                    "needs_review": build.review_list(records)},
                                                   indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "diff.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "diff.md").write_text(diff_markdown(report, folder.name), encoding="utf-8")
    return {"status": "pending" if report["changes"] or report["needs_review"] else "no_changes",
            "ref": f"pending/{folder.name}", "folder": str(folder), "diff": report}


def _price(pair):
    return f"${pair[0]:g} / ${pair[1]:g}" if pair else "—"


def diff_markdown(report, version):
    """A readable diff report (English and Chinese headings), also shown in Settings."""
    lines = [f"# Catalog update {version} / 目录更新 {version}", "",
             f"Compared with / 对比对象: `{report['base']}` on {report['compared_on']}; "
             f"official pages read / 官方页面读取时间: {report['fetched_at']}", "",
             "Prices are USD per million input / output tokens. 价格为每百万输入 / 输出 token 的美元价。", ""]
    sections = [
        ("added", "Added / 新增", lambda x: f"{x['display_name']} (`{x['model_id']}`, {x['provider']}): {_price(x['price'])}"),
        ("price_up", "Price increases / 涨价", lambda x: f"{x['display_name']}: {_price(x['old'])} → {_price(x['new'])}"),
        ("price_down", "Price decreases / 降价", lambda x: f"{x['display_name']}: {_price(x['old'])} → {_price(x['new'])}"),
        ("deprecating", "Deprecating / 即将下线",
         lambda x: f"{x['display_name']}: shuts down {x['date']}" + (f", replacement `{x['replacement']}`" if x.get("replacement") else "")),
        ("retired", "Retired / 已下线", lambda x: f"{x['display_name']}: shut down {x['date']}"),
        ("removed", "No longer listed / 不再列出", lambda x: f"{x['display_name']} (`{x['model_id']}`)"),
        ("conflicts", "Official vs aggregator / 官方与聚合平台不一致（以官方为准）",
         lambda x: f"{x['display_name']} {x['field']}: official ${x['official']:g}, {x['source']} ${x['aggregator']:g} "
                   f"([{x['aggregator_name']}]({x['url']}))"),
        ("needs_review", "Needs review, not used / 需要人工核对，暂不使用", lambda x: f"{x['display_name']}: {'; '.join(x['reasons'])}"),
        ("carried_over", "Kept from the catalog in use / 沿用当前目录", lambda x: f"`{x}`"),
        ("discovered", "Seen on aggregators only, not added / 只在聚合平台出现，未加入",
         lambda x: f"[{x['name']}]({x['url']}) listed {x['listed_on']}: check the official page"),
    ]
    for key, title, line in sections:
        items = report.get(key) or []
        lines += [f"## {title} ({len(items)})", ""]
        lines += [f"- {line(item)}" for item in items] or ["- none / 无"]
        lines.append("")
    for key, title in (("fetch_failures", "Pages not downloaded / 未能下载的页面"),
                       ("parser_failures", "Parsers that need attention / 需要检查的解析器"),
                       ("aggregator_errors", "Aggregator lists not read / 未能读取的聚合列表")):
        if report.get(key):
            lines += [f"## {title}", ""] + [f"- {name}: {value}" for name, value in report[key].items()] + [""]
    return "\n".join(lines)


def report_for(ref, on=None):
    """(diff, markdown) for a version waiting to be applied. A pending update has its own report from the time
    it was prepared; a bundled version is compared with the catalog in use now (no aggregator check)."""
    if ref.startswith("pending/"):
        folder = store._folder(ref)
        return json.loads((folder / "diff.json").read_text(encoding="utf-8")), (folder / "diff.md").read_text(encoding="utf-8")
    on = on or datetime.now(timezone.utc).date()
    payload = store.load(ref)
    report = store.diff(store.load(store.active_ref()), payload, on)
    report.update(discovered=[], carried_over=[], base=store.active_ref(), compared_on=on.isoformat(),
                  fetched_at=payload.get("fetched_at"))
    return report, diff_markdown(report, ref.partition("/")[2])


# ------------------------------------------------------------------ weekly check (background sync)

def cadence(db, value=None):
    """Off or Weekly (default Weekly); stored in the local database, next to the background sync."""
    db.execute("CREATE TABLE IF NOT EXISTS catalog_update_schedule (id INTEGER PRIMARY KEY CHECK(id=1), cadence TEXT NOT NULL, last_run TEXT)")
    if value is not None:
        if value not in CADENCES:
            raise ValueError("Unknown update schedule.")
        db.execute("INSERT INTO catalog_update_schedule(id, cadence) VALUES (1, ?) "
                   "ON CONFLICT(id) DO UPDATE SET cadence=excluded.cadence", (value,))
    row = db.execute("SELECT cadence FROM catalog_update_schedule WHERE id=1").fetchone()
    return row[0] if row else "Weekly"


def last_run(db):
    cadence(db)
    row = db.execute("SELECT last_run FROM catalog_update_schedule WHERE id=1").fetchone()
    return row[0] if row else None


def check_due(db, now=None, runner=run):
    """Run the update when the weekly check is on and the last one is a week old. Called by background sync."""
    if cadence(db) == "Off":
        return None
    now = now or datetime.now(timezone.utc)
    latest = last_run(db)
    if latest and (now - datetime.fromisoformat(latest)).total_seconds() < WEEK:
        return None
    result = runner()
    if result["status"] != "offline":  # try again at the next sync when the network was down
        db.execute("INSERT INTO catalog_update_schedule(id, cadence, last_run) VALUES (1, ?, ?) "
                   "ON CONFLICT(id) DO UPDATE SET last_run=excluded.last_run", (cadence(db), now.isoformat()))
    return result["status"]


def main(argv):
    """run.py catalog update|apply|rollback|status"""
    import argparse
    parser = argparse.ArgumentParser(prog="run.py catalog")
    commands = parser.add_subparsers(dest="action", required=True)
    update = commands.add_parser("update", help="read the official pages and prepare an update to review")
    update.add_argument("--check", action="store_true", help="check without writing to the local catalog")
    update.add_argument("--from-snapshot", help="use a snapshot folder instead of the network")
    update.add_argument("--sources", help="a sources.json to use instead of data/catalog/sources.json")
    update.add_argument("--aggregators", help="a JSON file {openrouter: ..., litellm: ...} instead of fetching")
    update.add_argument("--no-aggregators", action="store_true", help="skip the OpenRouter / LiteLLM cross-check")
    update.add_argument("--on", help="compare prices on this day (YYYY-MM-DD), default today")
    apply = commands.add_parser("apply", help="use a pending or bundled version (default: the newest one waiting)")
    apply.add_argument("ref", nargs="?")
    commands.add_parser("rollback", help="go back to the version used before the last apply")
    commands.add_parser("status", help="the version in use and what is waiting")
    args = parser.parse_args(argv)
    if args.action == "update":
        lists = {} if args.no_aggregators else json.loads(Path(args.aggregators).read_text(encoding="utf-8")) if args.aggregators else None
        result = run(args.from_snapshot, json.loads(Path(args.sources).read_text(encoding="utf-8")) if args.sources else None, lists,
                     datetime.fromisoformat(args.on).date() if args.on else None, read_only=args.check)
        if args.check:
            from src.catalog.entry_audit import check_web_entries

            output = check_web_entries(from_snapshot=args.from_snapshot,
                                       on=datetime.fromisoformat(args.on).date() if args.on else None)
            report = result.get("diff", {})
            errors = {**result.get("errors", {}), **report.get("fetch_failures", {}),
                      **report.get("parser_failures", {}), **report.get("aggregator_errors", {}), **output}
            for row in report.get("needs_review", ()):
                errors.setdefault(row["model_id"], {"error": "official API price or capability needs review"})
            print(json.dumps({"status": "review" if errors else "ok", "errors": errors,
                              "compared_on": report.get("compared_on"), "diff": report},
                             ensure_ascii=False, indent=2))
            return int(bool(errors))
        if result["status"] == "offline":
            print(f"Could not reach the official pages. Still using {result['active']}; the bundled snapshot is "
                  f"{result['bundled']} ({result['bundled_date']}).")
            return 1
        print(Path(result["folder"], "diff.md").read_text(encoding="utf-8"))
        print(f"Written to {result['folder']}. Review it, then apply in Settings → Models and prices, "
              f"or run: python run.py catalog apply {result['ref']}")
        return 0
    if args.action == "apply":
        waiting = store.candidates()
        ref = args.ref or (waiting[0] if waiting else None)
        if not ref:
            print("Nothing is waiting to be applied.")
            return 1
        print(f"Now using {store.apply(ref)}.")
        return 0
    if args.action == "rollback":
        previous = store.rollback()
        print(f"Now using {previous}." if previous else "There is no earlier version to go back to.")
        return 0 if previous else 1
    info = store.summary()
    print(json.dumps(info, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
