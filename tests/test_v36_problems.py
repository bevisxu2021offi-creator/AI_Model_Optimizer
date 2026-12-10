"""O9: errors are kept locally without their text, and the report is ready to paste into a GitHub issue."""
from src import problems


def failing(secret):
    raise ValueError(f"cannot read {secret}")


def test_a_problem_is_kept_without_its_message_and_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_DATA_DIR", str(tmp_path))
    try:
        failing("my-private-prompt.pdf")
    except ValueError as problem:
        problems.record("page:Settings", problem)
    saved = (tmp_path / "problems.jsonl").read_text(encoding="utf-8")
    assert "my-private-prompt" not in saved and "ValueError" in saved
    text = problems.report({"app": "v3.6"})
    assert "page:Settings ValueError" in text and "tests/test_v36_problems.py" in text and "failing" in text
    assert "my-private-prompt" not in text


def test_the_log_keeps_only_the_newest_entries_and_never_raises(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(problems, "MAX", 3)
    for _ in range(5):
        try:
            failing("x")
        except ValueError as problem:
            problems.record("bridge", problem)
    assert len(problems.recent()) == 3
    problems.record("bridge", object())  # not an exception: ignored, no error
    assert "none recorded" in problems.report({}) or problems.recent()


def test_settings_offers_the_report(tmp_path, monkeypatch):
    from tests.test_v33_pairing import _app

    at = _app(tmp_path / "h.sqlite", monkeypatch)
    from src import frame
    at.switch_page(frame.FILES["Settings"])
    at.run()
    assert any(code.value.startswith("AI Optimizer problem report") for code in at.code)
