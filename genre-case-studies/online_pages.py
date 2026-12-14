#!/usr/bin/env python3
"""
Read review pages saved from online magazines and pull out each article's
metadata and text, for coding. Works alongside rbp_pages.py (Rock's Backpages
and Pitchfork), and handles everything else:

  - HTML pages saved from a browser, from any site. The text comes from the
    page's structured data where there is any (articleBody / reviewBody),
    otherwise from the largest run of paragraphs on the page.
  - RTF files (.rtf, or the TXT.rtf inside an .rtfd folder), for pages that
    would not save and were copied into TextEdit instead.

Writes the same two files as rbp_pages.py:
  reviews_text.jsonl   full text: copyrighted, stays on your own computer
  reviews_index.csv    metadata only, safe to share

Usage:
  python3 online_pages.py FOLDER_OR_FILES... [--out-dir DIR]

Needs: beautifulsoup4, striprtf  (pip install beautifulsoup4 striprtf)
Pitchfork and Rock's Backpages pages are passed to rbp_pages.py's reader.
"""

import argparse
import csv
import html
import json
import os
import re
import sys
from urllib.parse import urlparse

from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbp_pages  # noqa: E402

SITE_NAMES = {
    "drownedinsound": "Drowned in Sound", "sputnikmusic": "Sputnikmusic", "exclaim": "Exclaim!",
    "thelineofbestfit": "The Line of Best Fit", "popmatters": "PopMatters", "allmusic": "AllMusic",
    "nme.com": "NME", "npr.org": "NPR", "slantmagazine": "Slant", "treblezine": "Treble",
    "spin": "Spin", "thequietus": "The Quietus", "stereogum": "Stereogum", "noripcord": "No Ripcord",
    "no-ripcord": "No Ripcord", "punknews": "Punknews", "theartsdesk": "The Arts Desk",
    "textura": "textura", "xlr8r": "XLR8R", "undertheradar": "Under the Radar",
    "theskinny": "The Skinny", "bigtakeover": "The Big Takeover", "theobelisk": "The Obelisk",
    "collective-zine": "Collective Zine", "inkl.com": "The Guardian (via inkl)",
    "beatsperminute": "Beats Per Minute", "diymag": "DIY", "post-trash": "Post-Trash",
    "metalreviews": "Metal Reviews", "cokemachineglow": "Cokemachineglow", "igloomag": "Igloo",
    "theseconddisc": "The Second Disc", "austinchronicle": "Austin Chronicle",
    "loudersound": "Louder", "hotpress": "Hot Press", "irishtimes": "The Irish Times",
    "bbc.co.uk": "BBC Music", "lunakafe": "Luna Kafé", "pastemagazine": "Paste",
    "avclub": "The A.V. Club", "tinymixtapes": "Tiny Mix Tapes", "clashmusic": "Clash",
    "theguardian": "The Guardian", "factmag": "Fact",
}
BOILERPLATE = re.compile(
    r"(cookie|subscribe|newsletter|sign up|log in|all rights reserved|advertis|"
    r"this is the archive of the observer|want to read ad-free)", re.I)


def site_of(*hay):
    h = " ".join(x for x in hay if x).lower()
    if "theguardian.com" in h and "observer" in h:
        return "The Observer"
    for k, v in SITE_NAMES.items():
        if k in h:
            return v
    return ""


def clean(t):
    return re.sub(r"[ \t\r\f\v\xa0]+", " ", html.unescape(t or "")).strip()


def ld_items(s):
    out = []
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', s, re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        stack = [d]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack += x
            elif isinstance(x, dict):
                out.append(x)
                stack += [v for k, v in x.items() if k in ("@graph",)]
    return out


def author_of(items, soup):
    for d in items:
        a = d.get("author")
        if isinstance(a, dict) and a.get("name"):
            return clean(a["name"])
        if isinstance(a, list):
            names = [clean(x.get("name", "")) for x in a if isinstance(x, dict) and x.get("name")]
            if names:
                return "; ".join(names)
    for sel in [("meta", {"name": "author"}), ("meta", {"property": "article:author"}),
                ("meta", {"name": "twitter:data1"})]:
        t = soup.find(*sel)
        if t and t.get("content") and not t["content"].startswith("http"):
            return clean(t["content"])
    t = soup.find(attrs={"rel": "author"}) or soup.find(class_=re.compile(r"\bauthor\b|byline", re.I))
    return clean(t.get_text(" ", strip=True)) if t else ""


def date_of(items, s):
    for d in items:
        for k in ("datePublished", "dateCreated"):
            if d.get(k):
                return str(d[k])[:10]
    m = re.search(r'(?:article:published_time|datePublished)["\']?\s*(?:content=)?["\':\s]+(\d{4}-\d\d-\d\d)', s)
    return m.group(1) if m else ""


def body_paras(soup, items):
    for d in items:
        for k in ("articleBody", "reviewBody"):
            if isinstance(d.get(k), str) and len(d[k].split()) > 80:
                return [clean(p) for p in d[k].split("\n") if clean(p)]
    for t in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form"]):
        t.decompose()
    # the container whose own paragraphs hold the most words
    best, best_w = None, 0
    for el in soup.find_all(["article", "main", "div", "section", "td"]):
        ps = el.find_all("p", recursive=False) or []
        w = sum(len(p.get_text().split()) for p in ps)
        if w > best_w:
            best, best_w = el, w
    paras = []
    if best is not None and best_w >= 80:
        paras = [clean(p.get_text(" ", strip=True)) for p in best.find_all("p", recursive=False)]
    else:
        # sites that keep the text outside <p> (Sputnikmusic, Exclaim!): the
        # element with the most text of its own, split on line breaks
        best, best_w = None, 0
        for el in soup.find_all(["div", "section", "article", "td", "span"]):
            own = " ".join(el.find_all(string=True, recursive=False))
            w = len(own.split())
            if w > best_w:
                best, best_w = el, w
        if best is not None:
            txt = best.get_text("\n", strip=True)
            paras = [clean(x) for x in txt.split("\n")]
    return [p for p in paras if p and not (len(p.split()) < 25 and BOILERPLATE.search(p))]


def parse_html(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    if not s.strip():
        return None, "empty file"
    if "rocksbackpages.com" in s[:300000] or ("pitchfork.com" in s[:200000] and '"@type":"Review"' in s.replace(" ", "")):
        r = rbp_pages.parse(path)
        return (r, "") if r else (None, "no article found")
    soup = BeautifulSoup(s, "html.parser")
    items = ld_items(s)
    canon = soup.find("link", rel="canonical")
    url = canon.get("href") if canon else ""
    if not url:
        og = soup.find("meta", property="og:url")
        url = og.get("content") if og else ""
    saved = re.search(r"saved from url=\(\d+\)(\S+)", s[:500])
    url = url or (saved.group(1) if saved else "")
    og_site = soup.find("meta", property="og:site_name")
    title_tag = soup.find("meta", property="og:title")
    title = clean(title_tag.get("content")) if title_tag else clean(soup.title.get_text()) if soup.title else ""
    text_all = soup.get_text(" ", strip=True)
    limit = bool(re.search(r"reached your (free )?article limit", text_all, re.I))
    publication = site_of(url, og_site.get("content") if og_site else "", os.path.basename(path), text_all[:3000])
    writer = author_of(items, soup)
    date = date_of(items, s)
    paras = body_paras(soup, items)
    note = "cut off at the free-article limit" if limit else ""
    return {
        "source": publication or "web", "title": title, "writer": writer, "publication": publication,
        "date": date, "date_iso": date, "standfirst": "", "url": url, "score": "", "badge": "",
        "rbp_artists": "", "rbp_subjects": "", "words": sum(len(p.split()) for p in paras),
        "file": os.path.basename(path), "note": note, "paragraphs": paras,
    }, ""


def parse_rtf(path):
    from striprtf.striprtf import rtf_to_text
    raw = open(path, encoding="cp1252", errors="replace").read()
    links = re.findall(r'HYPERLINK "([^"]+)"', raw)
    t = rtf_to_text(raw, errors="ignore")
    lines = [clean(x) for x in t.replace(" ", "\n").split("\n")]
    lines = [x for x in lines if x and x not in ("Tweet",) and "Attachment.png" not in x and "unknown.svg" not in x]
    name = os.path.basename(os.path.dirname(path)) if path.endswith("TXT.rtf") else os.path.basename(path)
    hay = name + " " + " ".join(links[:5])
    publication = site_of(hay)
    writer, date = "", ""
    m = re.search(r"^by ([A-Z][\w .'-]+)$", "\n".join(lines[:12]), re.M | re.I)
    if m:
        writer = m.group(1).title() if m.group(1).isupper() else m.group(1)
    m = re.search(r"By (.+?)\(\"https?://[^)]*author[^)]*\"\)\s*\|\s*([A-Z][a-z]+ \d{1,2}, \d{4})", t)
    if m:
        writer, date = clean(m.group(1)), m.group(2)
    paras = [x for x in lines if len(x.split()) >= 12]
    return {
        "source": publication or "web", "title": lines[0] if lines else name, "writer": writer,
        "publication": publication, "date": date, "date_iso": "", "standfirst": "", "url": "",
        "score": "", "badge": "", "rbp_artists": "", "rbp_subjects": "",
        "words": sum(len(p.split()) for p in paras), "file": name, "note": "from RTF",
        "paragraphs": paras,
    }, ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+")
    p.add_argument("--out-dir", default=".")
    a = p.parse_args()
    files = []
    for x in a.paths:
        if os.path.isdir(x):
            for root, dirs, names in os.walk(x):
                dirs[:] = [d for d in dirs if not d.endswith("_files") and d != "__MACOSX"]
                for n in names:
                    if n.startswith("._"):
                        continue
                    if n.lower().endswith((".html", ".htm", ".rtf")):
                        files.append(os.path.join(root, n))
        else:
            files.append(x)
    rows, seen, problems = [], set(), []
    for f in sorted(files):
        r, why = parse_rtf(f) if f.lower().endswith(".rtf") else parse_html(f)
        if not r or r["words"] < 60:
            problems.append((f, why or "too little text (%s words)" % (r["words"] if r else 0)))
            continue
        key = r["url"] or (r["publication"], r["title"].lower())
        if key in seen:
            problems.append((f, "duplicate"))
            continue
        seen.add(key)
        rows.append(r)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "reviews_text.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    keys = ["source", "title", "writer", "publication", "date", "date_iso", "url", "score", "badge",
            "words", "file", "note"]
    with open(os.path.join(a.out_dir, "reviews_index.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("Read %d articles. Wrote reviews_text.jsonl (keep private) and reviews_index.csv." % len(rows))
    for f, why in problems:
        print("  not read: %s (%s)" % (os.path.basename(f), why), file=sys.stderr)


if __name__ == "__main__":
    main()
