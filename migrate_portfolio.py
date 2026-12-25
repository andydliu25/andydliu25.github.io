#!/usr/bin/env python3
"""Move existing portfolio entries into per-project folders, without replacing their writing."""
from pathlib import Path
import json
import re
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".pdf", ".avif", ".bmp", ".mp4", ".webm", ".ico", ".zip"}
LINK = re.compile(r'(\]\()([^)\n]+)(\))')

def frontmatter(path):
    parts = path.read_text(encoding="utf-8").split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError(f"Invalid entry: {path.name}")
    return json.loads(parts[1]), parts[2]

def body_links(body, replace):
    # Do not rewrite code examples.
    in_code = False
    lines = []
    for line in body.splitlines(keepends=True):
        if line.startswith("```"):
            in_code = not in_code
        if not in_code:
            line = LINK.sub(lambda m: m[1] + replace(m[2]) + m[3], line)
        lines.append(line)
    return "".join(lines)

def migrate():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    # These shared assets remain available to About and CV.
    keep = {site.get("portrait"), site.get("resume")}
    plans = []
    used = set()
    for section, prefix in (("projects", "project-"), ("research", "research-")):
        for entry in sorted(ROOT.glob(prefix + "*.md")):
            slug = entry.stem[len(prefix):]
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
                raise ValueError(f"Invalid slug: {slug}")
            folder = ROOT / section / slug
            if folder.exists():
                raise ValueError(f"Destination already exists: {folder.relative_to(ROOT)}")
            meta, body = frontmatter(entry)
            mapping = {}
            cover = meta.get("cover")
            def add(name):
                if not name or urlsplit(name).scheme or name.startswith("#"):
                    return name
                source = Path(name)
                if source.is_absolute() or len(source.parts) != 1 or source.suffix.lower() not in MEDIA:
                    raise ValueError(f"Unsupported local asset in {entry.name}: {name}")
                if not (ROOT / source).is_file():
                    raise ValueError(f"Missing source asset: {name}")
                if name not in mapping:
                    if name == cover:
                        target = "cover" + source.suffix.lower()
                    else:
                        short = source.name.removeprefix(slug + "-")
                        target = "assets/" + short
                    if target in mapping.values():
                        raise ValueError(f"Asset name collision in {slug}: {target}")
                    mapping[name] = target
                return mapping[name]
            # Set up the mapping before rewriting Markdown and metadata.
            if cover:
                meta["cover"] = add(cover)
            body = body_links(body, add)
            for link in meta.get("links", []):
                link["url"] = add(link["url"])
            if meta.get("layout") == "minilang":
                for name in ("compiler-examples.json", "loops_and_branching.zip", "optimization_comparison.zip"):
                    if not (ROOT / name).is_file():
                        raise ValueError(f"Missing MiniLang file: {name}")
                    mapping[name] = "assets/" + name
            plans.append((entry, folder, meta, body, mapping))
            used.update(mapping)
    if not plans:
        print("No flat project entries to migrate.")
        return
    # Validation finishes before moving any file. Copy first, so assets shared by
    # multiple entries are retained in each project's folder.
    for entry, folder, meta, body, mapping in plans:
        folder.mkdir(parents=True)
        for name,target in mapping.items():
            dest = folder / target
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, dest)
        (folder / "project.md").write_text(
            "---\n" + json.dumps(meta, ensure_ascii=False, indent=2) + "\n---" + body,
            encoding="utf-8")
    for entry, *_ in plans:
        entry.unlink()
    for name in used - keep:
        (ROOT / name).unlink()
    print(f"Migrated {len(plans)} entries; {len(used)} project assets organized.")

    # Refresh the obsolete instructions in the original repository README,
    # without discarding other edits.
    readme = ROOT / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8")
        text = re.sub(r"- To add a project, copy .*?\n",
            "- To add a project, create `projects/your-slug/project.md` using `item.example.md`. "
            "For research, use `research/your-slug/project.md`.\n", text)
        text = re.sub(r"- Upload photos, diagrams and PDFs directly .*?\n",
            "- Store each project's cover next to its Markdown file and its figures, PDFs and downloads "
            "in its own `assets/` folder. Reference them as `cover.png` or `assets/my-file.png`. "
            "Shared portrait and CV files remain at the repository root.\n", text)
        readme.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    migrate()
