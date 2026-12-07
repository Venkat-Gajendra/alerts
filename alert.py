
from playwright.sync_api import sync_playwright
from pathlib import Path

URL = "https://www.pvrcinemas.com/cinemasessions/Chennai/PVR-Palazzo-The-Nexus-Vijaya-Mall/388"

def debug_pvr():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        responses = []

        page.on("response", lambda r: responses.append({
            "status": r.status,
            "url": r.url
        }) if any(x in r.url.lower() for x in
                  ["api", "session", "movie", "cinema"]) else None)

        response = page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(15000)

        print("HTTP STATUS:", response.status if response else None)
        print("PAGE TITLE:", page.title())
        print("FINAL URL:", page.url)

        text = page.locator("body").inner_text()

        print("\n--- PAGE TEXT (FIRST 5000 CHARS) ---")
        print(text[:5000])

        print("\n--- MATCHES ---")
        for word in ["dune", "part three", "december", "21", "book"]:
            print(word, ":", word in text.lower())

        print("\n--- API / NETWORK RESPONSES ---")
        for item in responses:
            print(item)

        page.screenshot(path="pvr_debug.png", full_page=True)
        Path("pvr_debug.txt").write_text(text, encoding="utf-8")

        browser.close()

if __name__ == "__main__":
    debug_pvr()
