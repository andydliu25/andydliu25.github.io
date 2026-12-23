# Andy D Liu — portfolio
A static, dependency-free multi-page site. Academic minimalism + modern engineering; light-by-default theme with a dark-mode switch, deep blue, English, optional portrait on About only. Project and research catalogs start empty.

## Preview
Run the following commands to build and preview locally:
```sh
python build.py
python -m http.server 8000 --directory dist
```
Then visit http://localhost:8000. Python 3.10+ is needed to rebuild, not to open the generated pages.

## Update content
- `site.json`: name, homepage text, interests, biography, portrait, CV and contact details. Empty optional fields are intentionally hidden.
- To add a project, copy `item.example.md` to a root-level file named `project-your-title.md`. Edit the JSON header (title, ISO date, domain, summary, optional cover, optional cover_alt, featured). Add the narrative after the second separator. For research, name the file `research-your-title.md`.
- Upload photos, diagrams and PDFs directly into the repository root. Reference as `my-file.png`, including in Markdown image links. The portrait and CV fields follow the same convention.
- Markdown supports headings ## and ###, paragraphs, unordered lists, inline code, bold, fenced code, links and images. Raw HTML, tables, math rendering and nested lists are not supported yet.
- Run `python build.py` to regenerate the entire site. Never manually edit `dist`; it is overwritten on rebuild.

## Publish via GitHub Pages
1. Create a new repository on GitHub (e.g., `<username>.github.io` for a root domain, or `portfolio` for a project site).
2. Upload all extracted files (no directories) to the repository root. Open `pages.yml` on GitHub, use the pencil icon, and change its filename to `.github/workflows/pages.yml` (or create a new file at that path with the same contents, then delete the root copy).
3. In repository Settings → Pages, select GitHub Actions as the source.
4. Run the Build and deploy portfolio workflow from Actions (subsequent main pushes run it automatically).
5. Open the URL shown by the successful deployment. Relative paths work for either repository type.

The repository and public deployment have not been created. No external services, analytics, fabricated projects, portrait, CV or contact links are included.
