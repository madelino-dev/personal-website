#!/usr/bin/env python3
"""Build the website into the _site folder.

You normally never run this yourself: GitHub runs it every time you
change a file. To preview on your own computer:

    pip install jinja2 pyyaml markdown
    python3 build.py
    python3 -m http.server -d _site 8000     # then open http://localhost:8000

Full text is extracted from each paper's PDF with `pdftotext` (part of
poppler). If pdftotext is not installed the site still builds, just
without the full-text sections.
"""
import datetime as dt
import html
import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
CATEGORY_TITLES = {"working": "Working Papers", "publication": "Publications",
                   "permanent": "Other Papers"}


# ------------------------------------------------------------------ helpers
def read_front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing the --- block at the top")
    meta = yaml.safe_load(m.group(1)) or {}
    body = re.sub(r"<!--.*?-->", "", m.group(2), flags=re.S).strip()
    return meta, body


def plain(md_text):
    """Markdown to plain text (for meta tags and llms.txt)."""
    h = markdown.markdown(md_text)
    return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()


def join_names(names):
    names = list(names)
    if len(names) <= 1:
        return "".join(names)
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def pdf_to_paragraphs(pdf):
    """Extract a PDF's text and rebuild readable paragraphs."""
    if not shutil.which("pdftotext"):
        return None
    try:
        raw = subprocess.run(["pdftotext", "-enc", "UTF-8", "-nopgbrk", str(pdf), "-"],
                             capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None
    paras, cur = [], []
    for line in raw.splitlines():
        s = line.strip()
        if re.fullmatch(r"\d{1,4}", s):          # page and line numbers
            continue
        if not s:
            if cur:
                paras.append(cur)
                cur = []
            continue
        cur.append(s)
    if cur:
        paras.append(cur)
    out = []
    for lines in paras:
        text = lines[0]
        for nxt in lines[1:]:
            if text.endswith("-") and nxt[:1].islower():
                text = text[:-1] + nxt               # re-join hyphenated words
            else:
                text += " " + nxt
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            out.append(text)
    return out if sum(len(p) for p in out) > 500 else None


def file_or_url(value, base):
    if not value:
        return ""
    if re.match(r"https?://", value):
        return value
    return f"{base}/{value.lstrip('/')}"


# ------------------------------------------------------------------ load
def load_site():
    site = yaml.safe_load((ROOT / "site.yml").read_text(encoding="utf-8"))
    url = os.environ.get("SITE_URL") or site.get("url", "")
    site["url"] = url.rstrip("/")
    site["base"] = urlparse(site["url"]).path.rstrip("/")   # "" or "/repo-name"
    site["bio_html"] = markdown.markdown(site.get("bio", ""))
    site["bio_text"] = plain(site.get("bio", ""))
    site["cv_url"] = file_or_url(site.get("cv", ""), site["base"])
    site["photo_url"] = file_or_url(site["photo"], site["base"]) if site.get("photo") else ""
    site["built"] = dt.date.today()
    return site


def load_papers(site):
    papers = []
    for path in sorted((ROOT / "_papers").glob("*.md")):
        meta, body = read_front_matter(path)
        p = dict(meta)
        slug = path.stem
        p["slug"] = slug
        p["category"] = p.get("category", "working")
        p["authors"] = p.get("authors") or [site["name"]]
        p["coauthors"] = [a for a in p["authors"] if a != site["name"]]
        p["coauthors_text"] = join_names(p["coauthors"])
        p["abstract_html"] = markdown.markdown(body) if body else ""
        p["abstract_text"] = plain(body) if body else ""
        d = p.get("date")
        if isinstance(d, str):
            d = dt.date.fromisoformat(d)
        p["date"] = d or dt.date(1900, 1, 1)
        p["year"] = p["date"].year
        p["month_name"] = MONTHS[p["date"].month - 1]
        p["page_path"] = f"{site['base']}/research/#{slug}"
        p["page_url"] = f"{site['url']}/research/#{slug}"

        # Files: a PDF named <slug>.pdf in the papers folder is picked up automatically.
        local_pdf = ROOT / "papers" / (p.get("pdf") or f"{slug}.pdf")
        p["has_local_pdf"] = local_pdf.exists()
        if p["has_local_pdf"]:
            p["pdf_file"] = local_pdf.name
            p["pdf_path"] = f"{site['base']}/papers/{local_pdf.name}"
            p["pdf_abs"] = f"{site['url']}/papers/{local_pdf.name}"
        else:
            p["pdf_path"] = p["pdf_abs"] = p.get("pdf_url", "")
        local_app = ROOT / "papers" / (p.get("appendix") or f"{slug}-appendix.pdf")
        if local_app.exists():
            p["appendix_path"] = f"{site['base']}/papers/{local_app.name}"
        else:
            p["appendix_path"] = p.get("appendix_url", "")

        # External identifiers
        p["doi_url"] = f"https://doi.org/{p['doi']}" if p.get("doi") else ""
        p["published_link"] = p.get("published_url") or p["doi_url"]
        p["nber_url"] = f"https://www.nber.org/papers/w{p['nber']}" if p.get("nber") else ""
        p["ssrn_url"] = (f"https://papers.ssrn.com/sol3/papers.cfm?abstract_id={p['ssrn']}"
                         if p.get("ssrn") else "")

        # Venue line
        if p["category"] == "publication" and p.get("journal"):
            bits = []
            if p.get("volume"):
                bits.append(f"vol. {p['volume']}" + (f"({p['issue']})" if p.get("issue") else ""))
            if p.get("pages"):
                bits.append(f"pp. {p['pages'].replace('-', '–')}")
            bits.append(f"{p['month_name']} {p['year']}")
            p["venue_detail"] = ", ".join(bits)
        else:
            p["venue_detail"] = p.get("date_label", "")

        # Full text
        p["fulltext"] = pdf_to_paragraphs(local_pdf) if p["has_local_pdf"] else None
        p["fulltext_path"] = f"{site['base']}/papers/{slug}.txt" if p["fulltext"] else ""
        p["fulltext_abs"] = f"{site['url']}/papers/{slug}.txt" if p["fulltext"] else ""
        p["word_count"] = sum(len(x.split()) for x in p["fulltext"]) if p["fulltext"] else 0

        p["jsonld"] = make_jsonld(p, site)
        p["citation"] = make_citation(p)
        p["bibtex"] = make_bibtex(p)
        papers.append(p)
    return papers


def make_jsonld(p, site):
    ld = {"@type": "ScholarlyArticle",
          "headline": p["title"], "name": p["title"],
          "author": [{"@type": "Person", "name": a} for a in p["authors"]],
          "datePublished": p["date"].isoformat(), "url": p["page_url"],
          "isAccessibleForFree": True}
    if p["abstract_text"]:
        ld["abstract"] = p["abstract_text"]
    if p["category"] == "publication" and p.get("journal"):
        ld["isPartOf"] = {"@type": "Periodical", "name": p["journal"]}
    if p.get("doi"):
        ld["identifier"] = ld["sameAs"] = f"https://doi.org/{p['doi']}"
    if p.get("previous_titles"):
        ld["alternateName"] = p["previous_titles"]
    if p["pdf_abs"]:
        ld["encoding"] = {"@type": "MediaObject", "encodingFormat": "application/pdf",
                          "contentUrl": p["pdf_abs"]}
    if p["word_count"]:
        ld["wordCount"] = p["word_count"]
        ld["associatedMedia"] = {"@type": "MediaObject", "encodingFormat": "text/plain",
                                 "contentUrl": p["fulltext_abs"]}
    return ld


def make_citation(p):
    authors = join_names(p["authors"])
    if p["category"] == "publication" and p.get("journal"):
        s = f"{authors} ({p['year']}). \"{p['title']}.\" {p['journal']}"
        if p.get("volume"):
            s += f" {p['volume']}" + (f"({p['issue']})" if p.get("issue") else "")
        if p.get("pages"):
            s += f": {p['pages'].replace('-', '–')}"
        s += "."
        if p.get("doi"):
            s += f" https://doi.org/{p['doi']}"
        return s
    s = f"{authors} ({p['year']}). \"{p['title']}.\" Working paper"
    if p.get("nber"):
        s += f", NBER Working Paper No. {p['nber']}"
    return s + "."


def make_bibtex(p):
    first = re.sub(r"[^a-z]", "", p["title"].split()[0].lower()) or "paper"
    if first in {"the", "a", "an", "do", "are", "why"} and len(p["title"].split()) > 1:
        first = re.sub(r"[^a-z]", "", p["title"].split()[1].lower())
    key = f"adelino{p['year']}{first}"
    fields = [("author", " and ".join(p["authors"])), ("title", "{" + p["title"] + "}"),
              ("year", str(p["year"]))]
    if p["category"] == "publication" and p.get("journal"):
        kind = "article"
        fields.append(("journal", p["journal"]))
        for k in ("volume", "number", "pages"):
            v = p.get("issue") if k == "number" else p.get(k)
            if v:
                fields.append((k, v.replace("-", "--") if k == "pages" else v))
        if p.get("doi"):
            fields.append(("doi", p["doi"]))
    else:
        kind = "techreport" if p.get("nber") else "unpublished"
        if p.get("nber"):
            fields += [("institution", "National Bureau of Economic Research"),
                       ("type", "Working Paper"), ("number", p["nber"])]
        else:
            fields.append(("note", "Working paper"))
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
    return f"@{kind}{{{key},\n{body}\n}}"


# ------------------------------------------------------------------ build
def main():
    site = load_site()
    papers = load_papers(site)
    groups = []
    for cat in ("working", "publication", "permanent"):
        items = sorted([p for p in papers if p["category"] == cat],
                       key=lambda p: (p.get("order", 999), -p["date"].toordinal()))
        if items:
            groups.append({"id": cat.replace("publication", "publications")
                           .replace("working", "working-papers").replace("permanent", "other-papers"),
                           "title": CATEGORY_TITLES[cat], "papers": items})

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                      autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    ctx = dict(site=site, papers=papers, groups=groups)

    def render(template, dest, **extra):
        dest = OUT / dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(env.get_template(template).render(**ctx, **extra), encoding="utf-8")

    render("home.html", "index.html", page_name="home")
    render("research.html", "research/index.html", page_name="research")
    (OUT / "papers").mkdir(exist_ok=True)
    for p in papers:
        if p["fulltext"]:
            header = (f"{p['title']}\n{join_names(p['authors'])}\n{p['citation']}\n"
                      f"Source: {p['page_url']}\n\n")
            (OUT / "papers" / f"{p['slug']}.txt").write_text(
                header + "\n\n".join(p["fulltext"]) + "\n", encoding="utf-8")
    render("404.html", "404.html", page_name="404")
    render("llms.txt", "llms.txt")
    render("llms-full.txt", "llms-full.txt")
    render("sitemap.xml", "sitemap.xml")
    render("robots.txt", "robots.txt")

    # Static files
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for f in (ROOT / "papers").glob("*"):
        if f.is_file() and not f.name.startswith("."):
            shutil.copy2(f, OUT / "papers" / f.name)
    if (ROOT / "CNAME").exists():
        shutil.copy2(ROOT / "CNAME", OUT / "CNAME")
    (OUT / ".nojekyll").write_text("")

    n_abs = sum(1 for p in papers if p["abstract_text"])
    n_txt = sum(1 for p in papers if p["fulltext"])
    print(f"Built {len(papers)} papers ({n_abs} with abstracts, {n_txt} with full text) into {OUT}")


if __name__ == "__main__":
    main()
