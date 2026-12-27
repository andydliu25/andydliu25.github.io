# Andy D Liu — engineering portfolio

Static, dependency-free project directory with separate technical project pages.

## Local preview

Run `python build.py`, then open `dist/index.html` after the build, or serve it using:

```sh
python -m http.server 8000 --directory dist
```

## Update content

- Edit `site.json` for homepage text, interests, academic highlights and professional links.
- Replace `banner.jpg` to update the homepage illustration.
- For a new project, create `projects/your-slug/project.md` using `item.example.md`; research can also live at `research/your-slug/project.md`. Both collections appear on the homepage.
- Put cover images beside project.md and figures/downloads in the project's own assets folder.
- Use `domain` for the primary technical area; optionally specify `domains` as a list for multiple categories.
- Use `type` for project classification (Independent, Student Organization, Research, Course Project, etc.). Existing projects can also be classified in the site.json project_types map.
- Edit `legal.md` for the Legal & Privacy page.
- Run `python test_build.py` to rebuild and check local links.

## Deployment

The GitHub Actions workflow at `.github/workflows/pages.yml` builds and deploys the dist directory. Never edit dist manually.

Only publish content that you are authorized to share. The redesigned portfolio does not publish a CV page or automatically compile a résumé. Public repository source files remain publicly accessible independently of the generated website.
