from src.quick_recommend import compare
from src.task_analyzer import demand


def evidence(score, width):
    return {"ratings": 0, "public_samples": 0, "quality": score, "half_width": width,
            "prior_basis": [{"source": "lmarena", "metrics": ["math"]}], "cost": 0.01}


def test_quality_intervals_overlap():
    assert compare(evidence(.7, .15), evidence(.6, .15))["quality_change"] == "similar"
    assert compare(evidence(.9, .05), evidence(.6, .05))["quality_change"] == "better"


def test_derivation_is_not_simple_arithmetic():
    assert demand("求极限 x→0 时 (sin x − x) / x³，并给出推导", "math") == "high"
