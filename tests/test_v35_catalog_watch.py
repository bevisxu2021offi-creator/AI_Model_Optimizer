from src.catalog import entry_audit


def test_catalog_check_flags_missing_plan_or_attachment_claim(monkeypatch):
    from src.catalog.entry_audit import _page

    url = "https://example.test/help"
    monkeypatch.setattr(entry_audit.fetch, "get", lambda *_: ("<h2>Chat Plan</h2><p>PDF only</p>", "text/html"))
    assert _page((url, (("PDF",), ("Chat Plan",)))) == {}
    result = _page((url, (("PNG", "JPEG"), ("Chat Plan",))))
    assert result == {"url": url, "error": "catalog claim needs review"}
