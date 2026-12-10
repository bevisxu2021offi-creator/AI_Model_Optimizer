"""Acceptance (spec 7): a simple task prefers the lighter model that clears the floor; a hard one the strongest."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from src.entry_recommend import recommend_entry
from src.plan import get_plan, save_plan
from tests.v35_fixtures import access

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("task,level,family,tier", [
    ("Summarize this memo in 5 bullet points.", "low", "Haiku", "lighter"),
    ("Summarize this memo in 5 bullet points.", "normal", "Sonnet", "lighter"),
    ("Summarize this memo in 5 bullet points.", "high", "Sonnet", "spared"),   # U19 default: save Opus
])
def test_plan_tier_follows_demand(tmp_path, task, level, family, tier):
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    pick = recommend_entry(path, task, level=level, api=False)["recommendation"]
    assert (pick["family"], pick["tier"]) == (family, tier)


def test_always_the_strongest_is_a_setting(tmp_path):
    """U19 ②: "难题都用最强" gives Opus to a hard task; the default saves it when Sonnet cannot be told apart."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    save_plan(path, strongest="always")
    pick = recommend_entry(path, "Summarize this memo in 5 bullet points.", level="high", api=False)["recommendation"]
    assert (pick["family"], pick["tier"]) == ("Opus", None)


def test_the_current_model_is_compared_not_ranked_first(tmp_path):
    """V3.6 U10 replaces the V3.5 rule "current model first", which kept the tag quiet on every task."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    result = recommend_entry(path, "Summarize this memo in 5 bullet points.", level="low", host="claude.ai",
                             current_model="Opus", api=False)
    assert (result["recommendation"]["family"], result["vs_current"]) == ("Haiku", "switch")


def test_three_page_text_pdf_prefers_the_lighter_entry(tmp_path):
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    memo = [dict(kind="pdf", size=2772, pages=3, text_layer=True)]
    result = recommend_entry(path, "Summarize this memo in 5 bullet points.", attachments=memo, api=False)
    assert result["attachment_needs"] == ["pdf_text"] and result["recommendation"]["family"] != "Opus"
    scan = [dict(kind="pdf", size=123981, pages=40, text_layer=False)]
    result = recommend_entry(path, "Find section 17 and the notice period in this scanned contract.",
                             attachments=scan, api=False)
    assert result["demand"] == "high" and result["recommendation"]["family"] in ("Opus", "Sonnet")
    assert result["recommendation"]["tier"] in (None, "spared")


def test_plan_tiers_file_is_current():
    assert subprocess.run([sys.executable, "scripts/plan_tiers.py", "--check"], cwd=ROOT).returncode == 0, (
        "run python scripts/plan_tiers.py, then python scripts/sync_shared.py")


def test_tier_rule_matches_javascript(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is needed to run the extension rules: install Node.js 20+ (https://nodejs.org) and rerun")
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro", "chatgpt-plus"), free=("chatgpt-free",))
    settings = get_plan(path)
    samples = [dict(task="Summarize this memo in 5 bullet points.", level=level, host=host)
               for level in ("low", "normal", "high") for host in ("claude.ai", "chatgpt.com", None)]
    samples.append(dict(task="求极限并给出推导", host="claude.ai"))
    script = """
    for (const file of ['shared_data','classify','entry_routes']) require('./extensions/chrome/' + file + '.js');
    const {samples, settings} = JSON.parse(require('fs').readFileSync(0, 'utf8'));
    process.stdout.write(JSON.stringify(samples.map(input => optimizerEntryRoutes.route(input, settings))));
    """
    output = subprocess.run([node, "-e", script], cwd=ROOT, input=json.dumps(dict(samples=samples, settings=settings)),
                            check=True, text=True, capture_output=True)
    for sample, offline in zip(samples, json.loads(output.stdout), strict=True):
        local = recommend_entry(path, **sample, api=False)
        assert local["recommendation"] == offline["recommendation"], sample
        assert local["alternatives"] == offline["alternatives"], sample
