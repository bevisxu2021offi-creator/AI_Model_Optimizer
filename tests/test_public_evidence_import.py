"""Cold-start evidence: official 'where to look' links and bulk import of reviewed results. No score is invented."""
import csv
import io
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from streamlit.testing.v1 import AppTest

from src.collectors.base import database
from src.public_evidence import (CSV_FIELDS, EVALUATION_SOURCES, current_rows, evaluation_guide, import_csv, save,
                                 template_csv)
from src.state import load_registry

APP = str(Path(__file__).resolve().parents[1] / "app.py")
REGISTRY = load_registry()
MODEL = REGISTRY.index[0]
EXACT = {"model": MODEL, "version": str(REGISTRY.at[MODEL, "version"]),
         "environment": str(REGISTRY.at[MODEL, "environment"])}


def evidence_csv(*rows, fields=CSV_FIELDS):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return out.getvalue().encode()


def row(**changes):
    return {**EXACT, "category": "code", "url": "https://example.org/eval", "successes": 40, "samples": 50, **changes}


def stored(path):
    with closing(sqlite3.connect(path)) as db:
        return db.execute("SELECT model_id, category, successes, samples, lower_score FROM public_evidence "
                          "ORDER BY category").fetchall()


def test_every_current_model_has_official_https_links():
    guide = evaluation_guide(REGISTRY)
    assert list(guide["model"]) == list(REGISTRY.index)
    assert set(REGISTRY["provider"]) <= set(EVALUATION_SOURCES), "every provider needs a 'where to look' link"
    for link in [*guide["model_page"], *guide["evaluations"]]:
        assert urlsplit(link).scheme == "https" and urlsplit(link).hostname
    assert not {"quality", "score", "successes"} & set(guide.columns), "the guide never shows a score"


def test_template_lists_exact_configurations_without_scores(tmp_path):
    rows = list(csv.DictReader(io.StringIO(template_csv(REGISTRY))))
    assert tuple(rows[0]) == CSV_FIELDS
    assert [r["model"] for r in rows] == list(REGISTRY.index)
    assert all(r["version"] and r["environment"] and not (r["successes"] or r["samples"] or r["url"]) for r in rows)
    with database(tmp_path / "h.sqlite") as db:  # an untouched template imports nothing
        assert import_csv(db, REGISTRY, template_csv(REGISTRY)) == (0, [(1, "No evidence rows found.")])


def test_import_matches_single_entry_and_is_idempotent(tmp_path):
    single, bulk = tmp_path / "single.sqlite", tmp_path / "bulk.sqlite"
    with database(single) as db:
        save(db, REGISTRY, model=MODEL, version=EXACT["version"], environment=EXACT["environment"],
             category="code", url="https://example.org/eval", successes=40, samples=50)
    data = evidence_csv(row(), row(category="math", successes=9, samples=12))
    for _ in range(2):
        with database(bulk) as db:
            assert import_csv(db, REGISTRY, data) == (2, [])
    assert len(stored(bulk)) == 2, "importing the same file twice adds no duplicates"
    assert stored(bulk)[0] == stored(single)[0], "bulk and single entry store the same Wilson lower bound"
    with database(bulk) as db:
        assert set(current_rows(db, REGISTRY)) == {("code", MODEL), ("math", MODEL)}


@pytest.mark.parametrize("bad,message", [
    ({"url": "http://example.org/eval"}, "Use a public HTTPS evidence URL."),
    ({"version": "not-the-current-version"}, "Evidence must match the exact model, version and execution environment."),
    ({"model": "made-up-model"}, "Evidence must match the exact model, version and execution environment."),
    ({"samples": 9, "successes": 5}, "Provide at least ten labeled binary outcomes for a supported category."),
    ({"successes": 60}, "Provide at least ten labeled binary outcomes for a supported category."),
    ({"category": "poetry"}, "Provide at least ten labeled binary outcomes for a supported category."),
    ({"successes": "about 40"}, "Successes and samples must be whole numbers."),
])
def test_one_bad_row_blocks_the_whole_file(tmp_path, bad, message):
    path = tmp_path / "h.sqlite"
    with database(path) as db:
        saved, problems = import_csv(db, REGISTRY, evidence_csv(row(), row(**bad)))
    assert saved == 0 and problems == [(3, message)]
    assert stored(path) == []


def test_wrong_columns_are_rejected(tmp_path):
    with database(tmp_path / "h.sqlite") as db:
        saved, problems = import_csv(db, REGISTRY, b"model,score\nx,0.9\n")
    assert saved == 0 and problems[0][1].startswith("CSV columns must be:")


@pytest.fixture
def settings(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    from src.frame import FILES
    at.switch_page(FILES["Settings"])
    at.run()
    assert not at.exception
    return at


def test_settings_catalog_shows_the_guide_and_bulk_import(settings):
    labels = [m.value for m in settings.markdown]
    assert "**Where to find public evaluations**" in labels
    assert "**Import reviewed evaluations from CSV**" in labels
    button = next(b for b in settings.button if b.label == "Import evaluations")
    assert button.disabled, "import stays disabled until a file is chosen and the review box is ticked"


def test_imported_evidence_raises_confidence_for_a_current_model(tmp_path):
    from src.quick_recommend import recommendation
    path, task = tmp_path / "h.sqlite", "Fix the bug in this Python function"
    assert recommendation(path, task, prior_source="price")["recommendation"]["confidence"] == "low", "cold start: price-tier estimate"
    rows = [row(model=m, version=str(REGISTRY.at[m, "version"]), environment=str(REGISTRY.at[m, "environment"]),
                successes=45) for m in REGISTRY.index[:3]]
    with database(path) as db:
        assert import_csv(db, REGISTRY, evidence_csv(*rows)) == (3, [])
    after = recommendation(path, task, prior_source="price")["recommendation"]
    assert after["model"] in REGISTRY.index[:3]
    assert after["confidence_reason"] == "public" and after["public_samples"] > 0
