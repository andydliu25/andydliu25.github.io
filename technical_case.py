"""Render long-form technical projects with the shared case-study layout."""
import re

def technical_case(item, markdown, inline, e, asset, figure):
    if item.get("format") == "html":
        # Trusted, reviewed HTML fragment maintained alongside this project.
        # Resolve its explicit local asset tokens through the shared validation.
        return re.sub(r'(src|href)="asset:([^"]+)"',
                      lambda match: f'{match[1]}="{e(asset(match[2], "../"))}"',
                      item["body"].strip())
    # Each numbered section gets the same heading and contents treatment as MiniLang.
    pattern = r"^## (.+)$"
    chunks = re.split(pattern, item["body"], flags=re.M)
    sections = []
    for title, content in zip(chunks[1::2], chunks[2::2]):
        anchor = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\. ", "", title).lower()).strip("-")
        sections.append((title, anchor, content))
    numbered = [s for s in sections if re.match(r"^\d+\. ", s[0])]
    out = '<nav class="case-toc" aria-label="On this page"><h2>On this page</h2><ol>'
    out += ''.join(f'<li><a href="#{a}">{e(t.split(". ", 1)[1])}</a></li>' for t,a,_ in numbered)
    out += '</ol></nav>'

    def render(content):
        lines = content.splitlines()
        blocks, buf = [], []
        def flush():
            if buf:
                blocks.append(markdown("\n".join(buf), "../"))
                buf.clear()
        i = 0
        while i < len(lines):
            line = lines[i]
            img = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", line)
            if img:
                flush()
                alt, name = img.groups()
                caption = alt
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and re.fullmatch(r"\*[^*]+\*", lines[j]):
                    caption = lines[j][1:-1]
                    i = j
                blocks.append(figure(asset(name, "../"), alt, caption))
            elif line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"[| :\-]+", lines[i+1]):
                flush()
                cells = lambda row: [x.strip() for x in row.strip("|").split("|")]
                header = cells(line)
                rows = []
                i += 2
                while i < len(lines) and lines[i].startswith("|"):
                    row = cells(lines[i])
                    if len(row) != len(header): raise ValueError("Invalid table row")
                    rows.append(row)
                    i += 1
                blocks.append('<div class="case-table-wrap"><table class="case-table"><thead><tr>' +
                    ''.join(f'<th scope="col">{inline(c, "../")}</th>' for c in header) +
                    '</tr></thead><tbody>' +
                    ''.join('<tr>'+''.join(f'<td>{inline(c, "../")}</td>' for c in row)+'</tr>' for row in rows) +
                    '</tbody></table></div>')
                continue
            elif re.fullmatch(r"- \[Schematic PDF\]\([^)]+\)", line):
                flush()
                path = re.fullmatch(r"- \[Schematic PDF\]\(([^)]+)\)", line).group(1)
                blocks.append(f'<a class="button" href="{e(asset(path, "../"))}" download>Schematic PDF</a>')
            elif re.fullmatch(r"\*[^*]+\*", line):
                flush()
                blocks.append(f'<p class="demo-note"><em>{e(line[1:-1])}</em></p>')
            else:
                buf.append(line)
            i += 1
        flush()
        return ''.join(blocks)
    for title, anchor, content in sections:
        out += f'<section class="case-section" id="{anchor}"><h2>{e(title)}</h2>{render(content)}</section>'
    return out
