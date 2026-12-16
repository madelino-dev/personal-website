# Manuel Adelino: academic website

A small, fast two-page website (Home and Research) built to be easy to read
for people, search engines, Google Scholar and AI tools. Every paper gets:

* an entry on the **Research** page with a click-to-open abstract (the text
  is in the page itself, so crawlers read it even when it's closed),
* the **PDF hosted on this site** at a plain address (`/papers/<name>.pdf`),
* the **full text** extracted from that PDF as plain text
  (`/papers/<name>.txt`), listed in `llms.txt` and the sitemap,
* machine-readable metadata (schema.org) describing the paper.

The site also publishes `llms.txt` (every paper and abstract in one short
file), `llms-full.txt` (everything including full texts), `sitemap.xml` and a
`robots.txt` that welcomes crawlers.

You never touch HTML. You edit two kinds of files:

| What | Where |
|---|---|
| Name, title, bio, links | `site.yml` |
| One file per paper | `_papers/<name>.md` |
| PDFs and appendices | `papers/<name>.pdf`, `papers/<name>-appendix.pdf` |

Every time you change a file on GitHub, the site rebuilds itself in about
a minute (you can watch it in the **Actions** tab).

---

## First-time setup (about 15 minutes, all in the browser)

1. **Create a GitHub account** at <https://github.com/signup> if you don't
   have one. Your username becomes part of the address, e.g. username
   `madelino` → `https://madelino.github.io`.

2. **Create the repository.** Click **+** (top right) → **New repository**.
   * Repository name: exactly `YOUR-USERNAME.github.io`
   * Public
   * Leave "Add a README" unchecked → **Create repository**.

3. **Upload the files.** On the new, empty repository page click
   **uploading an existing file**. Unzip the folder you were given, open it,
   select **everything inside it** and drag it onto the page.
   * The folder contains a hidden folder called `.github`. On a Mac press
     **Cmd + Shift + .** in Finder to show hidden files so it gets selected
     too (on Windows: View → Show → Hidden items).
   * Scroll down and click **Commit changes**. Large uploads take a minute.

4. **Turn on GitHub Pages.** Go to **Settings → Pages**. Under
   "Build and deployment", set **Source** to **GitHub Actions**.

5. **Run the first build.** Go to the **Actions** tab → click
   **Build and publish site** on the left → **Run workflow** → **Run workflow**.
   When the dot turns green (about 1 to 2 minutes), your site is live at
   `https://YOUR-USERNAME.github.io`.

6. **Check that `.github` came through.** If the Actions tab shows no
   "Build and publish site" workflow, the hidden folder didn't upload. Fix:
   **Add file → Create new file**, type the name
   `.github/workflows/deploy.yml`, paste the contents of that file from the
   zip, and click **Commit changes**.

### Optional but recommended

* **Tell Google about the site.** Add it in
  [Google Search Console](https://search.google.com/search-console), then
  submit `https://YOUR-USERNAME.github.io/sitemap.xml` under **Sitemaps**.
* **Point the old site here.** On Google Sites, replace the Publications
  and Working Papers pages with a link to the new site, or unpublish it.
  Update the link on your Fuqua and NBER profiles too.
* **Use your own domain** (e.g. `manueladelino.com`): buy it from any
  registrar, then in **Settings → Pages → Custom domain** type it in and
  follow GitHub's DNS instructions. Nothing in the files needs to change.

---

## Everyday editing

### Add or replace a PDF

Open the `papers` folder → **Add file → Upload files** → drop the PDF →
**Commit changes**. Name it after the paper's file in `_papers`:
`_papers/missing-ltv-cycle.md` ↔ `papers/missing-ltv-cycle.pdf`.
Uploading a file with the same name replaces the old one. An appendix is
`papers/missing-ltv-cycle-appendix.pdf`. The full text is extracted
automatically on the next build.

### Add a new paper

Open `_papers` → **Add file → Create new file**. Name it with short
lowercase words joined by dashes, ending in `.md`
(e.g. `mortgage-lock-in-housing-investment.md`). Paste and fill in:

```yaml
---
category: working          # working, publication, or permanent
order: 1                   # position in its list (1 = top)
title: The Title of the Paper
authors:
- Manuel Adelino
- First Coauthor
- Second Coauthor
date: '2026-12-01'         # used for sorting and citations
date_label: December 2026  # what is shown for working papers
status: Revise and resubmit   # optional
nber: '34824'              # optional: NBER working paper number
ssrn: '5707802'            # optional: SSRN abstract id
# For published papers, also:
# journal: Journal of Finance
# volume: '72'
# issue: '3'
# pages: 999-1038
# doi: 10.1111/jofi.12495
# published_url: https://...   (if different from the DOI link)
# Optional extras:
# awards: [Best Paper Award, ...]
# previous_titles: [Old title of the paper]
# appendix_url / data_url / code_url / slides_url / pdf_url: https://...
# press: [{name: VoxEU, url: https://...}]
---

The abstract goes here, as plain text. *Markdown* works.
```

Remember to bump the `order` of the other papers in that list if you want
the new one on top.

### Move a working paper to publications

Edit its file: change `category: working` to `category: publication`, add
`journal`, `volume`, `issue`, `pages`, `doi`, and set `order`.

### Change the bio, title, photo or CV

Edit `site.yml`. For a photo, upload a square image to `assets` (e.g.
`assets/photo.jpg`) and set `photo: "assets/photo.jpg"`. To host your CV
here, upload `assets/cv.pdf` and set `cv: "assets/cv.pdf"`.

---

## Preview on your own computer (optional)

```bash
pip install jinja2 pyyaml markdown      # once
python3 build.py                        # needs pdftotext (poppler) for full text
python3 -m http.server -d _site 8000    # open http://localhost:8000
```

## How it works

`build.py` reads `site.yml` and `_papers/*.md`, extracts text from the PDFs
in `papers/` with `pdftotext`, and writes plain HTML into `_site/` using the
templates in `templates/`. The GitHub Actions workflow in
`.github/workflows/deploy.yml` runs it on every change and publishes the
result. There is no database and no JavaScript framework; the pages work
with JavaScript turned off, which is what crawlers see.
