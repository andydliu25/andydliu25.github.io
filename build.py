#!/usr/bin/env python3
"""Build a static, dependency-free portfolio for GitHub Pages."""
import html, json, re, shutil
from pathlib import Path
from datetime import date
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text())
NAV = [("Home","index.html"),("Projects","projects.html"),("Research","research.html"),("About","about.html"),("CV","cv.html")]
def e(x): return html.escape(str(x),quote=True)
MEDIA_EXTENSIONS = {".png",".jpg",".jpeg",".webp",".gif",".svg",".pdf",".avif",".bmp",".mp4",".webm",".ico",".zip"}
def asset(path,prefix="",item=None):
    if not path: return ""
    p = Path(path)
    if p.is_absolute() or ".." in p.parts or p.suffix.lower() not in MEDIA_EXTENSIONS:
        raise ValueError(f"Missing or invalid asset: {path}")
    directory = item["_directory"] if item else ROOT
    if directory == ROOT and len(p.parts) != 1:
        raise ValueError(f"Missing or invalid root asset: {path}")
    if not (directory/p).is_file():
        raise ValueError(f"Missing asset: {directory / p}")
    destination = Path("assets")
    if directory != ROOT:
        destination /= item["_section"]
        destination /= item["slug"]
    destination /= p
    return prefix + quote(destination.as_posix(),safe="/")
def safe_link(url,prefix="",item=None):
    if not urlsplit(url).scheme: return asset(url,prefix,item)
    if urlsplit(url).scheme in ("https","http","mailto"): return url
    raise ValueError(f"Unsupported link: {url}")
def inline(s,prefix,item=None):
    # Deliberately supports a small, documented Markdown subset; HTML stays escaped.
    tokens = re.split(r'(!?\[[^\]]*\]\([^)]+\)|`[^`]+`|\*\*[^*]+\*\*)',s)
    result=[]
    for t in tokens:
        m=re.fullmatch(r'(!?)\[([^\]]*)\]\(([^)]+)\)',t)
        if m:
            bang,label,url=m.groups(); url=e(safe_link(url,prefix,item))
            result.append(f'<img src="{url}" alt="{e(label)}" loading="lazy">' if bang else f'<a href="{url}">{e(label)}</a>')
        elif t.startswith('`') and t.endswith('`') and len(t)>1: result.append(f'<code>{e(t[1:-1])}</code>')
        elif t.startswith('**') and t.endswith('**') and len(t)>4: result.append(f'<strong>{e(t[2:-2])}</strong>')
        else: result.append(e(t))
    return "".join(result)
def markdown(s,prefix,item=None):
    out=[]; para=[]; items=[]; code=None
    def flush():
        if para: out.append("<p>"+inline(" ".join(para),prefix,item)+"</p>"); para.clear()
        if items: out.append("<ul>"+"".join("<li>"+inline(x,prefix,item)+"</li>" for x in items)+"</ul>"); items.clear()
    for line in s.splitlines():
        if line.startswith("```"):
            if code is None: flush(); code=[]
            else: out.append("<pre><code>"+e("\n".join(code))+"</code></pre>"); code=None
        elif code is not None: code.append(line)
        elif not line.strip(): flush()
        elif line.startswith(("## ","### ")):
            flush(); level=3 if line.startswith("### ") else 2
            out.append(f"<h{level}>"+inline(line[level+1:],prefix,item)+f"</h{level}>")
        elif line.startswith("- "):
            if para: flush()
            items.append(line[2:])
        else:
            if items: flush()
            para.append(line)
    if code is not None: raise ValueError("Unclosed Markdown code block")
    flush(); return "\n".join(out)
def catalog(section):
    result=[]
    stem_prefix = "project-" if section=="projects" else "research-"
    sources = [(p,p.stem[len(stem_prefix):]) for p in ROOT.glob(stem_prefix+"*.md")]
    sources += [(p,p.parent.name) for p in (ROOT/section).glob("*/project.md")]
    seen=set()
    for f,slug in sorted(sources):
        if slug in seen: raise ValueError(f"Duplicate entry: {section}/{slug}")
        seen.add(slug)
        parts=f.read_text(encoding="utf-8").split("---",2)
        if len(parts)!=3 or parts[0].strip(): raise ValueError(f"{f}: expected JSON front matter between --- lines")
        data=json.loads(parts[1]); data["slug"]=slug; data["body"]=parts[2]
        data["_directory"]=f.parent; data["_section"]=section
        for a in ["title","date","domain","summary"]:
            if not isinstance(data.get(a),str) or not data[a].strip(): raise ValueError(f"{f}: missing {a}")
        date.fromisoformat(data["date"])
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug): raise ValueError(f"Invalid slug: {slug}")
        asset(data.get("cover",""),item=data)
        result.append(data)
    return sorted(result,key=lambda x:x["date"],reverse=True)
def contact_links():
    c=SITE["contact"]
    links=[]
    for key,label in [("email","Email"),("github","GitHub"),("linkedin","LinkedIn")]:
        if c.get(key):
            url="mailto:"+c[key] if key=="email" else safe_link(c[key])
            links.append(f'<a href="{e(url)}">{label}</a>')
    return "".join(links)
def page(title,active,body,prefix=""):
    navigation="".join(f'<li><a href="{prefix}{path}"'+(' aria-current="page"' if name==active else '')+f'>{name}</a></li>' for name,path in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(SITE['intro'])}"><title>{e(title)} | {e(SITE['name'])}</title>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('portfolio-theme')==='dark'?'dark':'light'}}catch{{document.documentElement.dataset.theme='light'}}</script>
<link rel="stylesheet" href="{prefix}assets/site.css"><script defer src="{prefix}assets/site.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a><div class="site-wrap"><header class="site-header"><div class="shell nav"><a class="brand" href="{prefix}index.html">{e(SITE['name'])}</a><nav aria-label="Main navigation"><ul class="navlinks" id="navlinks">{navigation}</ul></nav><div class="navtools"><button class="icon-button" id="theme-toggle" type="button" aria-label="Toggle color theme">Dark</button><button class="icon-button menu-button" id="menu-toggle" type="button" aria-expanded="false" aria-controls="navlinks">Menu</button></div></div></header><main id="main" class="shell">{body}</main><footer class="footer"><div class="shell footer-inner"><span>{e(SITE['name'])} · {e(SITE['institution'])}</span><div class="footer-links">{contact_links()}</div></div></footer></div></body></html>"""
def write(path, content):
    p=OUT/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding="utf-8")
def heading(title,desc=""):
    return f'<div class="page-header"><h1>{e(title)}</h1>'+ (f'<p>{e(desc)}</p>' if desc else '')+"</div>"
def card(item,section,prefix=""):
    cover=asset(item.get("cover",""),prefix,item)
    img=f'<img src="{e(cover)}" alt="{e(item.get("cover_alt",item["title"]))}" loading="lazy">' if cover else ""
    return f'<article class="project-card" data-domain="{e(item["domain"])}" data-date="{e(item["date"])}">{img}<div class="card-body"><div class="meta">{e(item["domain"])} · {e(item.get("date_label", item["date"][:4]))}</div><h3><a href="{prefix}{section}/{item["slug"]}.html">{e(item["title"])}</a></h3><p>{e(item["summary"])}</p></div></article>'
def empty(message,identifier="",hidden=False):
    return f'<div class="empty" {f"id={identifier}" if identifier else ""} {"hidden" if hidden else ""}><p>{e(message)}</p></div>'
def project_figure(src, alt, caption, cover=False):
    cls = "case-figure project-figure" + (" project-cover" if cover else "")
    return (f'<figure class="{cls}"><a class="image-zoom" href="{e(src)}" data-image-zoom '
            f'aria-label="Enlarge {e(alt)}"><img src="{e(src)}" alt="{e(alt)}"'
            + (' loading="lazy"' if not cover else '') + '></a>'
            + (f'<figcaption>{e(caption)}</figcaption>' if caption else '') + '</figure>')
def project_metadata(item):
    fields = item.get("project_meta", {})
    if not fields: return ""
    order = ("Context", "Role", "Timeline", "Tools", "Status")
    return '<dl class="project-meta">' + ''.join(
        f'<div><dt>{e(label)}</dt><dd>{e(fields[label])}</dd></div>'
        for label in order if fields.get(label)) + '</dl>'
def build():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(); (OUT/"assets").mkdir(); write(".nojekyll","")
    for f in ROOT.iterdir():
        if f.is_file() and (f.name in ("site.css","site.js") or f.suffix.lower() in MEDIA_EXTENSIONS):
            shutil.copy2(f,OUT/"assets"/f.name)
    projects,research=catalog("projects"),catalog("research")
    for item in projects+research:
        directory=item["_directory"]
        if directory==ROOT: continue
        files=[p for p in directory.iterdir() if p.is_file()]
        files+=list((directory/"assets").rglob("*"))
        for f in files:
            if f.is_file() and f.suffix.lower() in MEDIA_EXTENSIONS:
                target=OUT/asset(f.relative_to(directory).as_posix(),item=item)
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(f,target)
    interests="".join(f"<li>{e(x)}</li>" for x in SITE["interests"])
    selected=[x for x in projects if x.get("featured")][:4] or projects[:4]
    featured='<div class="cards">'+''.join(card(x,"projects") for x in selected)+'</div>' if selected else empty("Project profiles will be published here.")
    home=f'<section class="hero"><div><div class="eyebrow">{e(SITE["role"])} · {e(SITE["institution"])}</div><h1>{e(SITE["headline"])}</h1><p class="intro">{e(SITE["intro"])}</p><div class="actions"><a class="button primary" href="projects.html">Explore projects</a><a class="button" href="about.html">About me</a></div></div><aside class="hero-aside"><h2>Areas of interest</h2><ul class="interest-list">{interests}</ul></aside></section><section class="section"><div class="section-heading"><h2>Selected work</h2><a href="projects.html">All projects →</a></div>{featured}</section>'
    write("index.html",page("Home","Home",home))
    domains=sorted(set(x["domain"] for x in projects))
    options="".join(f'<option value="{e(d)}">{e(d)}</option>' for d in domains)
    filters=f'<div class="filters"><div class="filter"><label for="domain">Technical domain</label><select id="domain"><option value="">All domains</option>{options}</select></div><div class="filter"><label for="sort">Sort by date</label><select id="sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></div><span class="count" id="count" aria-live="polite">{len(projects)} projects</span></div>'
    grid='<div class="cards" id="gallery">'+''.join(card(x,"projects") for x in projects)+'</div>'
    write("projects.html",page("Projects","Projects",heading("Projects","Engineering work, organized by technical domain.")+'<div class="page-body">'+filters+grid+empty("No projects published yet." if not projects else "No projects match this domain.","filter-empty",bool(projects))+'</div>'))
    research_cards='<div class="cards">'+''.join(card(x,"research") for x in research)+'</div>' if research else empty("Research and experience profiles will be published here.")
    write("research.html",page("Research","Research",heading("Research & experience")+'<div class="page-body">'+research_cards+'</div>'))
    portrait=asset(SITE.get("portrait",""))
    picture=f'<img class="portrait" src="{e(portrait)}" alt="{e(SITE["name"])}">' if portrait else ""
    about=heading("About")+f'<div class="page-body about-grid"><div class="prose"><h2>{e(SITE["name"])}</h2><p>{e(SITE["about"])}</p><h2>Beyond engineering</h2><p>{e(SITE["personal"])}</p></div><aside>{picture}<dl class="about-info"><dt>Institution</dt><dd>{e(SITE["institution"])}</dd><dt>Field</dt><dd>Electrical engineering</dd></dl>{contact_links()}</aside></div>'
    write("about.html",page("About","About",about))
    resume=asset(SITE.get("resume",""))
    cv = (
        f'<div class="cv-actions">'
        f'<a class="button primary" href="{e(resume)}" download>Download CV (PDF)</a>'
        f'<a class="button" href="{e(resume)}" target="_blank" rel="noopener">Open PDF</a>'
        f'</div>'
        f'<iframe class="cv-preview" src="{e(resume)}#view=FitH" title="Résumé PDF preview"></iframe>'
    ) if resume else empty("A downloadable CV will be available here.")
    write("cv.html",page("CV","CV",heading("Curriculum vitae")+'<div class="page-body">'+cv+'</div>'))
    for section,items,active in [("projects",projects,"Projects"),("research",research,"Research")]:
        for item in items:
            img=asset(item.get("cover",""),"../",item)
            cover=project_figure(img, item.get("cover_alt",item["title"]),item.get("cover_caption",""),True) if img else ""
            layout = item.get("layout")
            render_markdown = lambda text,prefix: markdown(text,prefix,item)
            render_inline = lambda text,prefix: inline(text,prefix,item)
            resolve_asset = lambda path,prefix="": asset(path,prefix,item)
            if layout == "minilang":
                from portfolio_extras import case_study
                article = case_study(item, item["_directory"], render_markdown, render_inline, e, resolve_asset)
            elif layout == "technical":
                from technical_case import technical_case
                article = technical_case(item, render_markdown, render_inline, e, resolve_asset, project_figure)
            else:
                article = render_markdown(item["body"], "../")
            tags = '<div class="tech-tags">' + ''.join(f'<span>{e(tag)}</span>' for tag in item.get("tags", [])) + '</div>' if item.get("tags") else ""
            article_class = "prose minilang-case" if layout=="minilang" else "prose technical-case" if layout=="technical" else "prose"
            metadata = project_metadata(item)
            actions = ""
            if item.get("links"):
                buttons = []
                for i, link in enumerate(item["links"]):
                    style = "button primary" if i == 0 else "button"
                    buttons.append(f'<a class="{style}" href="{e(safe_link(link["url"], "../", item))}">{e(link["label"])}</a>')
                actions = '<div class="actions">' + ''.join(buttons) + '</div>'
                if item.get("links_note"):
                    actions += f'<p class="project-link-note">{e(item["links_note"])}</p>'
            body=f'<header class="page-header detail-header"><a class="back" href="../{section}.html">← {active}</a><div class="eyebrow">{e(item["domain"])}{("" if metadata else " · "+e(item.get("date_label",item["date"][:4])))}</div><h1>{e(item["title"])}</h1><p>{e(item.get("subtitle",item["summary"]))}</p>{metadata}{tags}{actions}</header><div class="page-body">{cover}<article class="{article_class}">{article}</article></div>'
            write(f'{section}/{item["slug"]}.html',page(item["title"],active,body,"../"))
    print(f"Built {len(list(OUT.rglob('*.html')))} pages in {OUT}")
if __name__=="__main__": build()
