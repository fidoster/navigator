"""Capture the README screenshots from a running app.

Start the app first (python app.py), run the evaluation once, then:

    python scripts/take_screenshots.py [--url http://127.0.0.1:5000]

Live model calls can take up to a minute, so waits are generous.
"""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "screenshots"
TIMEOUT = 180_000


def shoot(page, name):
    """Full-page capture: grow the viewport to the page height first, so the
    sticky sidebar spans the whole image instead of floating mid-page."""
    page.wait_for_timeout(600)
    height = page.evaluate("document.documentElement.scrollHeight")
    page.set_viewport_size({"width": 1440, "height": max(900, height)})
    page.wait_for_timeout(200)
    page.screenshot(path=OUT / name)
    page.set_viewport_size({"width": 1440, "height": 900})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:5000")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    OUT.mkdir(exist_ok=True)

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            # No Playwright browser downloaded: use the Edge that ships with Windows.
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)

        # 1. Teacher: analyse the built-in example assignment.
        page.goto(f"{base}/teacher")
        page.click("#load-example")
        page.click("#analyze-btn")
        page.wait_for_selector(".task", timeout=TIMEOUT)
        shoot(page, "01-assignment-check.png")

        # 2. Hand the generated instructions to the persona review.
        page.get_by_text("Review these instructions with personas").click()
        page.wait_for_url("**/personas")
        page.click("#persona-btn")
        page.wait_for_selector("#synthesis:not(.hidden)", timeout=TIMEOUT)
        shoot(page, "03-persona-review.png")

        # 3. Student: the "can AI write my draft" example.
        page.goto(f"{base}/student")
        page.get_by_text("Can AI write my report draft").click()
        page.wait_for_selector(".verdict", timeout=TIMEOUT)
        shoot(page, "02-student-check.png")

        # 4. Evaluation dashboard (shows the last saved run).
        page.goto(f"{base}/evaluation")
        page.wait_for_selector(".metrics", timeout=30_000)
        shoot(page, "04-evaluation.png")

        # 5. How it works.
        page.goto(f"{base}/about")
        shoot(page, "05-how-it-works.png")

        browser.close()
    print(f"Saved screenshots to {OUT}")


if __name__ == "__main__":
    main()
