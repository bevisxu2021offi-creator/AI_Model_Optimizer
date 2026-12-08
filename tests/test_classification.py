"""Everyday task classification.

Three fixtures, each balanced across languages and the five categories:
- category_cases.csv:   written together with the first rules (V3.2). Optimistic; ≥85% overall, ≥80% Chinese.
- category_holdout.csv: written before the rules were generalised; only generic word classes were added after
                        reading its misses, never sentence-specific rules. Must stay ≥80%.
- category_blind.csv:   written after the rules were final and never used to change them. It is the honest
                        estimate of accuracy on new text (68% when written); the floor only guards regressions.
Do not add rules to make a specific fixture sentence pass.
"""
import csv
from pathlib import Path

import pytest

from src.classifier import classify
from src.config import CATEGORIES

FIXTURES = Path(__file__).parent / "fixtures"


def load(name):
    return list(csv.DictReader((FIXTURES / f"{name}.csv").open(encoding="utf-8")))


CASES, HOLDOUT, BLIND = load("category_cases"), load("category_holdout"), load("category_blind")


def misses(rows):
    return [(row["text"], row["category"], classify(row["text"])) for row in rows
            if classify(row["text"])[0] != row["category"]]


def accuracy(rows):
    return sum(classify(row["text"])[0] == row["category"] for row in rows) / len(rows)


@pytest.mark.parametrize("rows,minimum", [(CASES, 60), (HOLDOUT, 60), (BLIND, 50)])
def test_fixture_is_balanced(rows, minimum):
    assert len(rows) >= minimum
    languages = [row["lang"] for row in rows]
    assert languages.count("zh") == languages.count("en")
    counts = {category: sum(row["category"] == category for row in rows) for category in CATEGORIES}
    assert len(set(counts.values())) == 1, counts


def test_holdout_accuracy():
    assert accuracy(HOLDOUT) >= 0.80, misses(HOLDOUT)


def test_blind_set_does_not_regress():
    assert accuracy(BLIND) >= 0.65, misses(BLIND)


@pytest.mark.parametrize("text,expected", [
    ("帮我算一下贷款月供，本金30万利率5%", "math"),
    ("Dockerfile 构建失败了", "code"),
    ("优化一下这个正则表达式", "code"),
    ("线性规划对偶问题怎么写", "math"),
    ("美国有多少个州", "knowledge"),
    ("伯克利大学在哪个城市", "knowledge"),
    ("三个人住店付了30元，老板退5元的问题错在哪", "reasoning"),
    ("A bat and ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?",
     "reasoning"),
])
def test_required_holdout_sentences_are_present(text, expected):
    assert {"text": text, "category": expected} in [{"text": r["text"], "category": r["category"]} for r in HOLDOUT]


def test_overall_accuracy():
    assert accuracy(CASES) >= 0.85, misses(CASES)


def test_chinese_accuracy():
    assert accuracy([row for row in CASES if row["lang"] == "zh"]) >= 0.80


@pytest.mark.parametrize("text,expected", [
    ("Write an email to my professor", "general"),
    ("Solve x^2-5x+6=0", "math"),
    ("帮我写一封给教授的邮件", "general"),
    ("帮我解一道概率题", "math"),
])
def test_reported_misclassifications_are_fixed(text, expected):
    category, confidence, method = classify(text)
    assert category == expected
    assert method == "rules" and confidence >= 0.7


def test_result_shape_and_fallbacks():
    category, confidence, method = classify("Help me write a Python script")
    assert category in CATEGORIES and 0 <= confidence <= 1 and method in {"rules", "ml", "default"}
    category, confidence, method = classify("嗯")
    assert (category, method) == ("general", "default") and confidence < 0.5


@pytest.mark.parametrize("task,category", [
    ("帮我写一封给教授的邮件", "general"),
    ("帮我解一道概率题", "math"),
    ("Write an email to my professor", "general"),
    ("Solve x^2-5x+6=0", "math"),
])
def test_everyday_tasks_get_a_recommendation(tmp_path, task, category):
    from src.quick_recommend import recommendation
    result = recommendation(tmp_path / "fresh.sqlite", task)
    assert result["category"] == category
    assert result["recommendation"] is not None, result["reason"]


def test_user_can_override_the_detected_category(tmp_path):
    from src.quick_recommend import recommendation
    assert recommendation(tmp_path / "db.sqlite", "帮我写一封给教授的邮件", category="knowledge")["category"] == "knowledge"
