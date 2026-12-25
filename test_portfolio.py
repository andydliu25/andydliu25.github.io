"""Smoke test the generated website, including future entries, using a temporary copy."""
from pathlib import Path
import shutil, subprocess, tempfile
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)/"site"
    shutil.copytree(root,work,ignore=shutil.ignore_patterns("dist",".git"))
    # Isolate empty-gallery fixtures from real portfolio content.
    for pattern in ("project-*.md", "research-*.md"):
        for existing in work.glob(pattern): existing.unlink()
    for section in ("projects", "research"):
        if (work/section).exists(): shutil.rmtree(work/section)
    subprocess.run(["python",str(work/"build.py")],check=True)
    def url(name): return (work/"dist"/name).as_uri()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1440,"height":900},color_scheme="dark")
        errors=[]
        page.on("pageerror",lambda error: errors.append(str(error)))
        page.goto(url("index.html"))
        assert page.title()=="Home | Andy D Liu"
        assert page.locator("html").get_attribute("data-theme")=="light"
        page.screenshot(path=str(root.parent/"portfolio-desktop.png"),full_page=True)
        page.locator("#theme-toggle").click()
        assert page.locator("html").get_attribute("data-theme")=="dark"
        page.screenshot(path=str(root.parent/"portfolio-dark.png"),full_page=True)
        page.locator("#theme-toggle").click()
        for label in ["Projects","Research","About","CV","Home"]:
            page.get_by_role("navigation").get_by_role("link",name=label,exact=True).click()
            assert page.get_by_role("navigation").get_by_role("link",name=label,exact=True).get_attribute("aria-current")=="page"
        page.set_viewport_size({"width":390,"height":844})
        page.screenshot(path=str(root.parent/"portfolio-mobile.png"),full_page=True)
        page.locator("#menu-toggle").click()
        page.get_by_role("navigation").get_by_role("link",name="Projects",exact=True).click()
        assert page.locator("#count").inner_text()=="0 projects"
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        # Test content is added only to the temporary test copy, never to the deliverable.
        template=(work/"item.example.md").read_text()
        (work/"project-first.md").write_text(template.replace("Your project title","Test first").replace("2026-12-22","2025-01-01"))
        (work/"project-second.md").write_text(template.replace("Your project title","Test second").replace("Digital IC & VLSI","Embedded systems"))
        subprocess.run(["python",str(work/"build.py")],check=True)
        page.reload()
        assert page.locator("#count").inner_text()=="2 projects"
        page.locator("#domain").select_option("Embedded systems")
        assert page.locator("#count").inner_text()=="1 project"
        page.locator("#domain").select_option("")
        page.locator("#sort").select_option("oldest")
        assert page.locator(".project-card h3").first.inner_text()=="Test first"
        page.get_by_role("link",name="Test first").click()
        assert page.get_by_role("heading",name="Overview").is_visible()
        assert not errors,errors
        browser.close()
print("Portfolio smoke tests passed.")
