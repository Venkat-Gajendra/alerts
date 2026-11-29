import requests
from playwright.sync_api import sync_playwright

URL = "https://www.pvrcinemas.com/cinemasessions/Chennai/PVR-Palazzo-The-Nexus-Vijaya-Mall/388"
NTFY_TOPIC = "my-secret-dune3-pvr-alert"  # Change to a unique topic name

def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="networkidle", timeout=60000)
        text = page.inner_text("body").lower()
        browser.close()

    # Check if Dec 21 is available AND Dune is listed
    if "dec
21" in text or ("21" in text and "dune" in text):
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=f"Dune 3 tickets for Dec 21 may be live at PVR Palazzo! {URL}".encode(),
            headers={"Title": "Dune 3 Tickets Alert!", "Priority": "urgent"},
        )
        print("Alert sent!")
    else:
        print("Not live yet.")

if __name__ == "__main__":
    check_tickets()