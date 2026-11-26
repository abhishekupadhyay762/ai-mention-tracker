"""
Keeps Streamlit Community Cloud apps awake.

It opens each app in a real (headless) browser, the same way a visitor would.
If the app is asleep, it clicks "Yes, get this app back up!" and waits for it
to start. A plain HTTP ping does NOT work for Streamlit, because the app only
wakes up when a browser loads it.

To add or remove an app, edit the APPS list below.
"""

import sys
import time
from playwright.sync_api import sync_playwright

APPS = [
    "https://seo-report.streamlit.app/",
    "https://ai-mention-tracker.streamlit.app/",
    "https://sitemap-audit.streamlit.app/",
    "https://core-web-vitals-score.streamlit.app/",
    "https://bulk-da-pa-checker-ab.streamlit.app/",
]

WAKE_TEXT = "get this app back up"
APP_READY = '[data-testid="stAppViewContainer"], [data-testid="stApp"]'


def find_wake_button(page):
    """Look for the wake-up button on the page and inside any frames."""
    for frame in page.frames:
        try:
            btn = frame.get_by_role("button", name=WAKE_TEXT)
            if btn.count() > 0 and btn.first.is_visible():
                return btn.first
        except Exception:
            pass
    return None


def app_is_ready(page):
    for frame in page.frames:
        try:
            if frame.locator(APP_READY).count() > 0:
                return True
        except Exception:
            pass
    return False


def visit(page, url):
    page.goto(url, wait_until="domcontentloaded", timeout=90_000)
    time.sleep(10)  # let the sleep screen or the app render

    btn = find_wake_button(page)
    if btn:
        print(f"  WAKING  {url} (it was asleep)")
        btn.click()
        # Waking can take a minute or two while the app restarts.
        for _ in range(24):
            time.sleep(10)
            if app_is_ready(page) and not find_wake_button(page):
                print(f"  AWAKE   {url}")
                return True
        if find_wake_button(page):
            print(f"  FAILED  {url} - still shows the sleep screen")
            return False
        print(f"  AWAKE?  {url} - wake clicked, app still loading")
        return True

    # Not asleep: stay a little so the visit counts as real traffic.
    time.sleep(20)
    status = "AWAKE  " if app_is_ready(page) else "VISITED"
    print(f"  {status} {url}")
    return True


def main():
    failed = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for url in APPS:
            page = browser.new_page()
            try:
                if not visit(page, url):
                    failed.append(url)
            except Exception as e:
                print(f"  ERROR   {url} - {e}")
                failed.append(url)
            finally:
                page.close()
        browser.close()

    if failed:
        print("\nThese apps need attention:\n  " + "\n  ".join(failed))
        sys.exit(1)  # makes GitHub email you that the run failed
    print("\nAll apps visited successfully.")


if __name__ == "__main__":
    main()
