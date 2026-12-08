"""Everyday task classification. Thresholds come from the V3.2 requirements: ≥85% overall, ≥80% Chinese."""
import csv
from pathlib import Path

import pytest

from src.classifier import classify
from src.config import CATEGORIES

CASES = list(csv.DictReader((Path(__file__).parent / "fixtures/category_cases.csv").open(encoding="utf-8")))


def accuracy(rows):
    return sum(classify(row["text"])[0] == row["category"] for row in rows) / len(rows)


def test_fixture_is_balanced():
    assert len(CASES) >= 60
    languages = [row["lang"] for row in CASES]
    assert languages.count("zh") == languages.count("en")
    assert {row["category"] for row in CASES} == set(CATEGORIES)


def test_overall_accuracy():
    misses = [(row["text"], row["category"], classify(row["text"])) for row in CASES
              if classify(row["text"])[0] != row["category"]]
    assert accuracy(CASES) >= 0.85, misses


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
