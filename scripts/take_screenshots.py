"""Capture the README screenshots from a running app, in English and Finnish.

    python scripts/take_screenshots.py [--url http://127.0.0.1:5000] [--lang en fi]

Each page is captured at 1440x900 (2x) the way a visitor sees it, plus two
phone captures at 390x844. With a live model the answers take a few seconds,
so waits are generous. Files go to screenshots/<lang>-<nn>-<page>.png.
"""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "screenshots"
TIMEOUT = 180_000
DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 390, "height": 844}
HANDOFF = {"en": "Review these instructions with personas", "fi": "Testaa nämä ohjeet persoonilla"}


def settle(page, ms=900, focus=None):
    """Let entrance animations finish, then scroll to the top or to `focus`."""
    page.wait_for_timeout(ms)
    if focus:
        page.locator(focus).first.evaluate(
            "el => window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 70)")
    else:
        page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(250)


def capture(browser, base, lang):
    ctx = browser.new_context(viewport=DESKTOP, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(f"{base}/lang/{lang}?next=/teacher")
    shot = lambda n, name: page.screenshot(path=OUT / f"{lang}-{n:02d}-{name}.png")

    settle(page)
    shot(1, "assignment-check-start")

    page.click("#run-example")
    page.wait_for_selector(".task", timeout=TIMEOUT)
    settle(page)
    shot(2, "assignment-check-result")

    page.get_by_text(HANDOFF[lang]).click()
    page.wait_for_url("**/personas")
    page.click("#persona-btn")
    page.wait_for_selector("#synthesis:not(.hidden)", timeout=TIMEOUT)
    settle(page)
    shot(4, "persona-review")

    page.goto(f"{base}/student")
    page.click(".examples-q button:nth-child(2)")
    page.wait_for_selector(".verdict", timeout=TIMEOUT)
    settle(page)
    shot(3, "student-check")

    page.goto(f"{base}/evaluation")
    page.wait_for_selector(".metrics", timeout=30_000)
    settle(page, 1200)
    shot(5, "evaluation")

    page.goto(f"{base}/about")
    settle(page)
    shot(6, "how-it-works")
    ctx.close()


def capture_phone(browser, base, lang, path, name, action=None, focus=None):
    ctx = browser.new_context(viewport=PHONE, device_scale_factor=3, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(f"{base}/lang/{lang}?next={path}")
    if action:
        action(page)
    settle(page, focus=focus)
    page.screenshot(path=OUT / f"{lang}-phone-{name}.png")
    ctx.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:5000")
    parser.add_argument("--lang", nargs="+", default=["en", "fi"], choices=["en", "fi"])
    args = parser.parse_args()
    base = args.url.rstrip("/")
    OUT.mkdir(exist_ok=True)

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            # No Playwright browser downloaded: use the Edge that ships with Windows.
            browser = p.chromium.launch(channel="msedge")
        for lang in args.lang:
            capture(browser, base, lang)

        def ask(page):
            page.click(".examples-q button:nth-child(3)")
            page.wait_for_selector(".verdict", timeout=TIMEOUT)

        capture_phone(browser, base, "fi", "/student", "student-check", ask, focus=".verdict")
        capture_phone(browser, base, "en", "/teacher", "assignment-check")
        browser.close()
    print(f"Saved screenshots to {OUT}")


if __name__ == "__main__":
    main()
