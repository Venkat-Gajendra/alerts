import requests
from playwright.sync_api import sync_playwright

URL = "https://www.pvrcinemas.com/cinemasessions/Chennai/PVR-Palazzo-The-Nexus-Vijaya-Mall/388"
NTFY_TOPIC = "my-secret-dune3-pvr-alert"  # Replace with your topic

def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        text = page.inner_text("body").lower()
        browser.close()

    if "dune" in text and "20" in text:
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=f"Dune 3 Dec 21 tickets live at PVR Palazzo! {URL}".encode(),
            headers={
                "Title": "Dune 3 Tickets Alert!",
                "Priority": "urgent",
            },
        )
        print("Alert sent!")
    else:
        print("Not live yet.")

if __name__ == "__main__":
    check_tickets()