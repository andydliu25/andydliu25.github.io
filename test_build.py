"""Dependency-free static build and link verification."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
import shutil, subprocess, tempfile
root=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name in ("href","src") and value and not value.startswith(("#","http","mailto:")): self.links.append(value)
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)/"site"; shutil.copytree(root,work,ignore=shutil.ignore_patterns("dist",".git"))
    # Isolate empty-gallery fixtures from real portfolio content.
    for pattern in ("project-*.md", "research-*.md"):
        for existing in work.glob(pattern): existing.unlink()
    for section in ("projects", "research"):
        if (work/section).exists(): shutil.rmtree(work/section)
    def build():
        subprocess.run(["python",str(work/"build.py")],check=True)
        pages=list((work/"dist").rglob("*.html"))
        for page in pages:
            parser=Links(); parser.feed(page.read_text())
            for link in parser.links:
                assert (page.parent/unquote(link)).is_file(),(page,link)
        return pages
    assert len(build())==5
    template=(work/"item.example.md").read_text()
    (work/"projects/example-one").mkdir(parents=True)
    (work/"projects/example-one/project.md").write_text(template.replace("Your project title","Test project").replace('"featured": false','"featured": true'))
    (work/"research/example-research").mkdir(parents=True)
    (work/"research/example-research/project.md").write_text(template)
    assert len(build())==7
    assert "Test project" in (work/"dist/index.html").read_text()
    assert 'data-domain="Digital IC &amp; VLSI"' in (work/"dist/projects.html").read_text()
    assert "<h2>Overview</h2>" in (work/"dist/projects/example-one.html").read_text()
print("Static build and link tests passed.")
