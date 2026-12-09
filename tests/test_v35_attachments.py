import pytest

from src.attachments import describe_image, validate_attachments


def test_bridge_metadata_rejects_names_and_unknown_fields():
    with pytest.raises(ValueError):
        validate_attachments([{"kind": "image", "name": "sample.png"}])


def test_invalid_image_is_rejected():
    with pytest.raises(ValueError):
        describe_image(b"not an image")


def test_attachment_examples_filter_web_entries(tmp_path):
    from pathlib import Path

    from src.attachments import describe_pdf
    from src.entry_recommend import recommend_entry
    from tests.v35_fixtures import access

    files = Path(__file__).resolve().parents[1] / "demo/fixtures/v3_5"
    path = tmp_path / "routing.sqlite"
    access(path, free=("chatgpt-free", "claude-free"))
    memo = dict(describe_pdf((files / "sample-memo.pdf").read_bytes()), pages=3, text_layer=True)
    scan = dict(describe_pdf((files / "sample-scan.pdf").read_bytes()), pages=40, text_layer=False)
    image = describe_image((files / "sample-traceback.png").read_bytes())
    result = recommend_entry(path, "Read the scan and the screenshot.", attachments=[scan, image])
    assert result["attachment_needs"] == ["pdf_visual", "image"]
    assert result["demand"] == "high"
    assert result["recommendation"]["site"] == "Claude" and result["excluded"]["attachment_unsupported"] == 1
    text = recommend_entry(path, "", attachments=[memo], intent="summarize")
    assert text["attachment_needs"] == ["pdf_text"]
    assert text["recommendation"]["kind"] == "free"
    with pytest.raises(ValueError):
        describe_pdf(b"%PDF-1.7 fake %%EOF")
    unknown = recommend_entry(path, "Summarize", attachments=[dict(kind="pdf")])
    assert unknown["recommendation"] is None and unknown["excluded"]["attachment_unknown"]


def test_pdf_parser_has_bounded_fallback():
    from pathlib import Path

    from src.attachments import describe_pdf

    sample = Path(__file__).resolve().parents[1] / "demo/fixtures/v3_5/sample-memo.pdf"
    result = describe_pdf(sample.read_bytes(), parse=True)
    assert result["state"] in ("unavailable", "parsed")
    if result["state"] == "parsed":
        assert result["pages"] == 3 and result["text_layer"] is True


def test_page_hint_counts_plain_page_objects_without_parsing():
    from pathlib import Path
    from src.attachments import page_hint

    root = Path(__file__).resolve().parents[1] / "demo/fixtures/v3_5"
    assert page_hint((root / "sample-memo.pdf").read_bytes()) == 3
    assert page_hint((root / "sample-scan.pdf").read_bytes()) == 40


def test_page_hint_is_unknown_when_pages_may_be_hidden_or_counted_twice():
    from pathlib import Path
    from src.attachments import page_hint

    memo = (Path(__file__).resolve().parents[1] / "demo/fixtures/v3_5/sample-memo.pdf").read_bytes()
    # Page objects inside compressed object streams are invisible without decompression.
    assert page_hint(memo.replace(b"/Type /Catalog", b"/Type /ObjStm", 1)) is None
    # An incremental update repeats objects from the earlier revision.
    assert page_hint(memo + b"\n1 0 obj\n<< /Type /Page >>\nendobj\nstartxref\n10\n%%EOF\n") is None
    assert page_hint(b"%PDF-1.7\nnothing here\n%%EOF\n") is None
    assert page_hint(b"x" * 12_000_001) is None
