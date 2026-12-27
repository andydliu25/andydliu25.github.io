"""Optional browser smoke test. Requires Playwright and its Chromium browser."""
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(root / "test_build.py")], check=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((root / "dist/index.html").as_uri())
    assert page.locator(".banner-image").evaluate("(img) => img.complete && img.naturalWidth > 0")
    assert page.locator("html").get_attribute("data-theme") == "light"
    page.locator("#theme-toggle").click()
    assert page.locator("html").get_attribute("data-theme") == "dark"
    page.locator("#theme-toggle").click()
    page.locator("#project-search").fill("___no_matching_project___")
    assert page.locator("#filter-empty").is_visible()
    page.locator("#project-search").fill("")
    page.locator("#sort").select_option("alpha")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.get_by_role("link", name="Legal & Privacy").click()
    assert page.get_by_role("heading", name="Institutional Affiliation").is_visible()
    assert not errors, errors
    browser.close()
print("Browser smoke test passed.")
