
import os
import re
import json
import requests
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = (
    "https://www.pvrcinemas.com/cinemasessions/"
    "Chennai/PVR-Palazzo-The-Nexus-Vijaya-Mall/388"
)

NTFY_TOPIC = "my-secret-dune3-pvr-alert"
STATE_FILE = Path("pvr_alert_state.json")

TARGET_DATE_PATTERNS = [
    r"20\s*dec",
    r"dec(?:ember)?\s*20",
    r"20[-/]\s*12",
]

def already_alerted():
    if not STATE_FILE.exists():
        return False
    try:
        return json.loads(STATE_FILE.read_text()).get(
            "alerted", False
        )
    except (ValueError, OSError):
        return False

def mark_alerted():
    STATE_FILE.write_text(json.dumps({"alerted": True}))

def check_tickets():
    if not NTFY_TOPIC:
        raise RuntimeError("Set the NTFY_TOPIC environment variable")

    if already_alerted():
        print("Alert already sent. Stopping.")
        return

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            page.locator("body").wait_for()
            page.wait_for_timeout(10000)

            text = page.locator("body").inner_text().lower()

            # Save page text for troubleshooting.
            Path("pvr_page_debug.txt").write_text(
                text, encoding="utf-8"
            )

            browser.close()

        has_movie = (
            "dune" in text
            or "dune: part three" in text
        )

        has_date = any(
            re.search(pattern, text)
            for pattern in TARGET_DATE_PATTERNS
        )

        # Basic booking-action heuristic.
        has_booking_action = any(
            word in text
            for word in ["book tickets", "book now", "select seats"]
        )

        if has_movie and has_date and has_booking_action:
            response = requests.post(
                f"https://ntfy.sh/{NTFY_TOPIC}",
                data=f"Dune tickets may be available for Dec 21. Verify here: {URL}",
                headers={
                    "Title": "PVR Palazzo Ticket Check",
                    "Priority": "urgent",
                },
                timeout=20
            )

            response.raise_for_status()
            mark_alerted()
            print("Alert sent!")

        else:
            print(
                f"Not confirmed: movie={has_movie}, "
                f"date={has_date}, booking={has_booking_action}"
            )

    except Exception as e:
        print(f"Check failed: {e}")

if __name__ == "__main__":
    check_tickets()
