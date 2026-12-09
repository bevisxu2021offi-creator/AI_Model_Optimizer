"""V3.4 P9 in a real browser: the footer links share one baseline and the tip's two buttons sit together."""
from playwright.sync_api import expect


def centre(locator):
    box = locator.bounding_box(timeout=10000)
    return box["y"] + box["height"] / 2


def test_footer_and_tip_layout(app, chromium):
    from tests.v35_fixtures import access
    access(app.history, free=("chatgpt-free",))
    page = chromium.new_page(locale="zh-CN", viewport={"width": 1280, "height": 900})
    page.goto(app.url)
    field = page.get_by_label("你想让 AI 帮你做什么？")
    expect(field).to_be_visible(timeout=30000)
    field.fill("Write a Python function that sums sales by month.")
    page.get_by_role("button", name="推荐模型").click()
    expect(page.locator(".aio-result")).to_be_visible(timeout=60000)
    page.mouse.wheel(0, 4000)
    page.wait_for_timeout(500)
    centres = [centre(page.get_by_text(name, exact=True).last) for name in ("实验室", "隐私说明", "启动离线 Demo")]
    centres.append(centre(page.get_by_text("版本 v3.5", exact=True)))
    assert max(centres) - min(centres) <= 2, centres
    connect = page.locator(".st-key-tip-connect button").bounding_box()
    close = page.locator(".st-key-tip-close button").bounding_box()
    assert abs((connect["y"] + connect["height"] / 2) - (close["y"] + close["height"] / 2)) <= 1
    assert 0 < close["x"] - (connect["x"] + connect["width"]) <= 16
