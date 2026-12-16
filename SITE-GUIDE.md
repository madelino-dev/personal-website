# Site guide: Manuel Adelino's academic website

Hand this file to an assistant (or read it yourself) before changing the site.
It describes what the site contains, how it is built, and how to do the
common updates. Last updated: December 2026.

---

## 1. Where everything lives

| Piece | Where |
|---|---|
| Source files | GitHub repository `madelino-dev/personal-website` (public) |
| Hosting | GitHub Pages, deployed by GitHub Actions (Settings > Pages > Source = "GitHub Actions") |
| Default address | `https://madelino-dev.github.io/personal-website/` (redirects to the custom domain once that is set) |
| Custom domain | Bought on Cloudflare. DNS records: four `A` records for `@` (185.199.108.153, .109.153, .110.153, .111.153) and a `CNAME` for `www` pointing to `madelino-dev.github.io`, all set to **DNS only** (grey cloud, never proxied, or HTTPS breaks). A `CNAME` file in the repo root holds the domain name. |
| Google Search Console | Domain property verified with a `TXT` record (`google-site-verification=...`) in Cloudflare. Keep that record. Sitemap submitted as `sitemap.xml`. |

Manuel edits everything through the GitHub website (upload files, or open a
file and click the pencil icon). He does not use the command line. Every
commit to `main` rebuilds and republishes the site in about two minutes
(watch the **Actions** tab; a red X means the build failed, click it for the log).

---

## 2. What the site contains

Two pages only, by design:

* **Home** (`/`): photo (`assets/photo.jpg`, shown as a circle), name, the two
  position lines, affiliations, a **Research** button and a **CV (PDF)**
  button, then email, Fuqua faculty page and NBER links. No bio and no
  research interests (removed at Manuel's request).
* **Research** (`/research/`): three sections, each with a navy heading and
  rule: **Working Papers**, **Publications**, **Other Papers** (permanent
  working papers). A bar at the top jumps to each section and has a
  "Show all abstracts" toggle. Each paper shows: title (links to the PDF),
  "with" coauthors, venue/date line, award tags, "Also circulated as" line
  when there are earlier titles, link buttons (PDF, Published version,
  NBER WP, SSRN, Appendix, Data, Code, Slides, press coverage), and a
  click-to-open **Abstract**. There is **no separate page per paper**
  (removed at Manuel's request). Each paper has an anchor:
  `/research/#<slug>`.

Header: only the links **Home** and **Research** (no name, no CV link).
Footer: name and affiliation, links to `llms.txt` and `llms-full.txt`,
"Updated <month year>". Background is white. Fonts: Source Serif 4
(text), Inter (labels and buttons). Accent color is navy `#0b3a7a`.

### Files the site publishes for crawlers and AI tools

| Address | What it is |
|---|---|
| `/papers/<slug>.pdf` | The paper's PDF, hosted on the site (no SSRN or Drive dependence) |
| `/papers/<slug>-appendix.pdf` | Appendix, if uploaded |
| `/papers/<slug>.txt` | Full text extracted automatically from the PDF with `pdftotext`, with a header giving title, authors, citation and source |
| `/llms.txt` | Short plain-text index: who Manuel is, then every paper with authors, venue, DOI/NBER, earlier titles, PDF and full-text links, and the abstract |
| `/llms-full.txt` | Everything in one file: metadata, abstract and full text of every paper |
| `/sitemap.xml` | Home, Research, every PDF and every `.txt`, plus the two llms files |
| `/robots.txt` | Allows all crawlers, points to the sitemap |
| `/404.html` | "Page not found" page |

The Home page carries schema.org `Person` data; the Research page carries a
`CollectionPage` with an `ItemList` of `ScholarlyArticle` entries (title,
authors, date, abstract, journal, DOI, PDF link, word count, full-text link).
Abstracts are inside `<details>` elements, so they are in the HTML even when
closed. The pages work with JavaScript off.

---

## 3. Repository layout

```
site.yml                 Name, positions, affiliation, email, photo, CV link, home-page links
_papers/<slug>.md        One file per paper: YAML front matter + abstract
papers/<slug>.pdf        PDFs (and <slug>-appendix.pdf), matched to _papers by file name
assets/photo.jpg         Headshot (square crop)
assets/css/style.css     All styling
assets/js/site.js        "Show all abstracts" toggle; opens an abstract when the URL has #<slug>
templates/               Jinja2 templates: base.html, home.html, research.html,
                         _entry.html (one paper), _links.html (link buttons),
                         llms.txt, llms-full.txt, sitemap.xml, robots.txt, 404.html
build.py                 Builds everything into _site/
.github/workflows/deploy.yml   Installs poppler-utils + jinja2/pyyaml/markdown, runs build.py,
                               publishes _site to GitHub Pages; passes SITE_URL from Pages settings
CNAME                    The custom domain (copied into the built site)
README.md                Setup and editing instructions for Manuel
SITE-GUIDE.md            This file
```

`build.py` reads `site.yml` and `_papers/*.md`, picks up `papers/<slug>.pdf`
and `papers/<slug>-appendix.pdf` automatically, extracts full text, sorts
each section by `order` (then newest date), renders the templates and copies
static files. The site address comes from the `SITE_URL` environment variable
set by the workflow, so nothing needs editing when the domain changes.

Local preview: `pip install jinja2 pyyaml markdown`, then `python3 build.py`,
then `python3 -m http.server -d _site 8000`.

---

## 4. Paper file format (`_papers/<slug>.md`)

The slug is short, lowercase, dash-separated (e.g. `missing-ltv-cycle`); the
PDF must be `papers/<slug>.pdf`.

```yaml
---
category: working            # working | publication | permanent
order: 1                     # position within its section, 1 = top (decimals OK)
title: Paper Title
authors:                     # full list in publication order, including Manuel Adelino
- Manuel Adelino
- Coauthor One
date: '2026-11-01'           # sorting, citations, metadata
date_label: November 2026    # shown for working papers
status: Revise and resubmit  # optional tag for working papers
ssrn: '1234567'              # optional SSRN abstract id
nber: '34824'                # optional NBER WP number
previous_titles:             # optional, shown as "Also circulated as"
- Old Title
# Publications also have:
journal: Journal of Finance
volume: '72'
issue: '3'
pages: 999-1038
doi: 10.1111/jofi.12495
published_url: https://...   # only if the link should differ from the DOI
# Optional links and extras:
pdf_url: https://...         # external PDF when no local file exists
appendix_url: https://...    # external appendix when no local file exists
data_url / code_url / slides_url: https://...
awards: [Best Paper Award, ...]
press: [{name: VoxEU, url: https://...}]
---

Abstract as plain text (Markdown allowed).
```

Coauthors are shown as "with X and Y" (Manuel is left out automatically).
Venue line for publications: *Journal*, vol. V(I), pp. A–B, Month Year.

---

## 5. How to do common updates

**New working paper**
1. Upload `papers/<slug>.pdf`.
2. Create `_papers/<slug>.md` with `category: working`, title, authors,
   date, date_label, ssrn/nber if any, and the abstract.
3. Set `order` (use `0.5` to put it on top without renumbering, or renumber the others).

**New draft of an existing paper**
Upload the PDF to `papers/` with the same name (it replaces the old one; the
full text updates automatically). Update the abstract, date and date_label in
the `.md` file if they changed. If the title changed, update `title` and add
the old one to `previous_titles`.

**Paper accepted or published**
Edit its `.md` file: `category: publication`, set `order` among publications,
add `journal`, `volume`, `issue`, `pages`, `doi` (and `published_url` if
needed), set `date` to the publication date. Optionally add awards. Replace
the PDF with the accepted manuscript if the journal allows posting. Keep the
`nber`/`ssrn` lines.

**Retire a working paper**
`category: permanent` (moves to Other Papers), or delete the `.md` file to
remove it.

**New category/section on the Research page** (e.g. "Policy writing")
In `build.py`: add the category key and heading to `CATEGORY_TITLES`, add it
to the `for cat in (...)` tuple in `main()` in the desired position, and give
it an anchor id in the `groups.append` line. Then papers use `category: <key>`.

**New page** (e.g. Teaching)
Add `templates/<name>.html` extending `base.html`; add a
`render("<name>.html", "<name>/index.html", page_name="<name>")` line in
`main()` of `build.py`; add a nav link in `templates/base.html` next to Home
and Research; add the URL to `templates/sitemap.xml`. Manuel wants the site
kept simple, so confirm before adding pages.

**Change home-page details, CV link or photo**
Edit `site.yml` (`position`, `affiliation`, `other_affiliations`, `email`,
`cv`, `links`, `photo`). For a new photo, upload a square image as
`assets/photo.jpg`.

**Styling**
All in `assets/css/style.css` (colors at the top in `:root`).

When giving Manuel a change, prefer sending complete replacement files plus
click-by-click GitHub steps (which folder, Add file > Upload files, or pencil
icon, then Commit changes), and remind him to hard-refresh
(Ctrl/Cmd + Shift + R).

---

## 6. Open items and decisions to remember

* Two papers still have no PDF or abstract: "Concentration and Cost
  Pass-Through: Evidence from Mortgage Pricing" (`concentration-cost-pass-through`)
  and "Do Investors Rely Only on Ratings? The Case of Mortgage-Backed
  Securities" (`investors-rely-only-on-ratings`).
* NBER's record of the published RFS mutual fund paper lists Clemens Sialm
  as an additional coauthor; the site follows Manuel's old site (without
  him). Unresolved.
* Two hosted PDFs are publisher versions: the Annual Review of Financial
  Economics article (has a "Downloaded from annualreviews.org" stamp) and
  the NBER Macroeconomics Annual chapter. Manuel should confirm posting
  rights or replace them with accepted manuscripts.
* Titles updated to match the latest PDFs, with old titles kept as
  "Also circulated as": "Interest Rate Pass-Through With Adjustable-Rate
  Mortgages" (was "Monetary Policy Pass-Through with ARMs") and "Dynamics of
  Housing Debt in the Recent Boom and Great Recession" (was "...Boom and Bust").
* The house-price-risk paper is NBER WP 25090 (the old site said 27090).
* Abstracts came from Manuel's own PDFs (latest versions). The Macro
  Annual chapter has no abstract; its summary paragraph from the
  introduction is used instead.
* Manuel's writing preference: no em dashes.
