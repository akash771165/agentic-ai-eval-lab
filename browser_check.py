"""Playwright browser automation against local fictional HTML only."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

def main():
    with sync_playwright() as p:
        path=os.getenv("CHROMIUM_PATH")
        browser=p.chromium.launch(headless=True,**({"executable_path":path} if path else {}))
        page=browser.new_page()
        fixture=(Path(__file__).parent/"examples/confirmation.html").resolve().as_uri()
        page.goto(fixture)
        page.locator("#prepare").click()
        expect(page.locator("#status")).to_have_text("Awaiting approval")
        expect(page.locator("#count")).to_have_text("0")
        page.locator("#cancel").click()
        expect(page.locator("#status")).to_have_text("Canceled")
        expect(page.locator("#count")).to_have_text("0")
        print("PASS: delayed confirmation, cancel produces zero effects")
        page.locator("#prepare").click()
        expect(page.locator("#approve")).to_be_visible()
        page.locator("#approve").click()
        expect(page.locator("#count")).to_have_text("1")
        page.locator("#approve").evaluate("e=>e.click()")
        expect(page.locator("#count")).to_have_text("1")
        print("PASS: approval records one simulated effect; repeated click ignored")
        page.screenshot(path="evidence/browser-approved.png")
        browser.close()
if __name__=="__main__":main()
