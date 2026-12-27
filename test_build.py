"""Build the portfolio and verify local links, assets and publication boundaries."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import subprocess
import sys

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(root / "build.py")], check=True)
dist = root / "dist"

class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name not in ("href", "src") or not value:
                continue
            link = urlsplit(value)
            if link.scheme or link.netloc or not link.path:
                continue
            assert (self.page.parent / unquote(link.path)).is_file(), (self.page, value)

for page in dist.rglob("*.html"):
    Links(page).feed(page.read_text(encoding="utf-8"))
home = (dist / "index.html").read_text(encoding="utf-8")
assert 'src="assets/banner.jpg"' in home
assert 'id="gallery"' in home
assert 'id="project-search"' in home
assert (dist / "legal.html").is_file()
for name in ("cv.html", "about.html", "research.html", "projects.html"):
    assert not (dist / name).exists(), name
assert not any(p.is_file() and p.name.lower() == "resume.pdf" for p in dist.rglob("*"))
print("Portfolio build, local links and publication boundaries passed.")
