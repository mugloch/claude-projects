#!/usr/bin/env python3
"""
Read review pages saved from a browser ("Web page, complete" or "HTML only")
and pull out each article's metadata and text. Reads Rock's Backpages article
pages and Pitchfork review pages (the text comes from the page's own
structured data, so the page needs no scrolling or expanding before saving).

Writes two files:
  reviews_text.jsonl   one article per line, with its full text. This stays on
                       your own computer: it is copyrighted, so it never goes
                       into the GitHub repo or onto the site.
  reviews_index.csv    metadata only (title, writer, publication, date, URL,
                       word count, subjects), safe to share.

Usage:
  python3 rbp_pages.py FOLDER_OR_FILES... [--out-dir DIR]
Folders are searched recursively; the "_files" folders browsers save next to
each page, and the "._" files macOS adds to zip archives, are skipped.
Standard library only.
"""

import argparse
import csv
import html
import json
import os
import re
import sys
from datetime import datetime


def text_of(fragment):
    """HTML fragment to plain text: tags removed, entities decoded, *italics* kept."""
    t = re.sub(r"<\s*(em|i)\s*>(.*?)<\s*/\s*(em|i)\s*>", r"*\2*", fragment, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    return re.sub(r"[ \t\r\f\v]+", " ", t).strip()


def span(s, cls):
    m = re.search(r'<span class="%s">(.*?)</span>' % cls, s, re.S)
    return text_of(m.group(1)) if m else ""


def parse_pitchfork(path, s):
    review = None
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "Review" and d.get("reviewBody"):
            review = d
            break
    if not review:
        return None
    paras = [re.sub(r"[ \t\xa0]+", " ", x).strip() for x in review["reviewBody"].split("\n")]
    paras = [x for x in paras if x]
    date = (review.get("datePublished") or "")[:10]
    score = re.search(r'<p class="[^"]*Rating-[^"]*">([\d.]+)</p>', s)
    badge = re.search(r'<p class="[^"]*BestNew[^"]*"[^>]*>(Best New [^<]+)</p>', s)
    item = (review.get("itemReviewed") or {}).get("name", "")
    return {
        "source": "Pitchfork",
        "title": item or review.get("headline", ""),
        "writer": "; ".join(a.get("name", "") for a in review.get("author", []) if isinstance(a, dict)),
        "publication": "Pitchfork",
        "date": date,
        "date_iso": date,
        "standfirst": html.unescape(review.get("description", "")),
        "url": review.get("url", ""),
        "score": score.group(1) if score else "",
        "badge": badge.group(1) if badge else "",
        "rbp_artists": "",
        "rbp_subjects": "",
        "words": sum(len(x.split()) for x in paras),
        "file": os.path.basename(path),
        "paragraphs": paras,
    }


def parse(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    if "pitchfork.com" in s[:200000] and '"@type":"Review"' in s.replace(" ", ""):
        return parse_pitchfork(path, s)
    a = s.find('<article class="panel')
    if a < 0:
        return None
    b = s.find("</article>", a)
    art = s[a:b if b > a else len(s)]
    title = re.search(r'<h1 class="article">(.*?)</h1>', art, re.S)
    standfirst = re.search(r'<div class="standfirst">(.*?)</div>', art, re.S)
    copy = re.search(r'<div class="copy">(.*?)</div>\s*(?:<p class="(?:copyright|article-footer)|<aside|<p>\s*©|$)', art, re.S)
    body = copy.group(1) if copy else art
    paras = [text_of(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)]
    paras = [p for p in paras if p]
    url = re.search(r'https?://www\.rocksbackpages\.com/Library/Article/[\w\-]+', s)
    subjects = sorted(set(re.findall(r'rocksbackpages\.com/Library/Subject/([\w\-]+)', s)))
    artists = sorted(set(re.findall(r'rocksbackpages\.com/Library/Artist/([\w\-]+)', art + s[b:b + 3000])))
    date_txt = span(art, "date")
    iso = ""
    for fmt in ("%d %B %Y", "%B %Y", "%Y"):
        try:
            iso = datetime.strptime(date_txt, fmt).strftime({"%d %B %Y": "%Y-%m-%d", "%B %Y": "%Y-%m", "%Y": "%Y"}[fmt])
            break
        except ValueError:
            pass
    return {
        "source": "Rock's Backpages",
        "title": text_of(title.group(1)) if title else "",
        "writer": span(art, "writer"),
        "publication": span(art, "publication"),
        "date": date_txt,
        "date_iso": iso,
        "standfirst": text_of(standfirst.group(1)) if standfirst else "",
        "url": url.group(0) if url else "",
        "rbp_artists": ";".join(artists),
        "rbp_subjects": ";".join(subjects),
        "words": sum(len(p.split()) for p in paras),
        "file": os.path.basename(path),
        "paragraphs": paras,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+")
    p.add_argument("--out-dir", default=".")
    a = p.parse_args()
    files = []
    for x in a.paths:
        if os.path.isdir(x):
            for root, dirs, names in os.walk(x):
                dirs[:] = [d for d in dirs if not d.endswith("_files")]
                files += [os.path.join(root, n) for n in names
                          if n.lower().endswith((".html", ".htm")) and not n.startswith("._")]
        else:
            files.append(x)
    rows, seen = [], set()
    for f in sorted(files):
        r = parse(f)
        if not r or not r["paragraphs"]:
            print("  skipped (no article found): %s" % f, file=sys.stderr)
            continue
        # the same article saved twice: match on its Rock's Backpages address,
        # or on title, writer and date when the address is missing
        key = r["url"] or (r["title"], r["writer"], r["date"])
        if key in seen:
            print("  skipped (duplicate): %s" % f, file=sys.stderr)
            continue
        seen.add(key)
        rows.append(r)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "reviews_text.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    keys = ["source", "title", "writer", "publication", "date", "date_iso", "standfirst", "url",
            "score", "badge", "rbp_artists", "rbp_subjects", "words", "file"]
    with open(os.path.join(a.out_dir, "reviews_index.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("Read %d articles. Wrote reviews_text.jsonl (keep private) and reviews_index.csv." % len(rows))
    for r in rows:
        print("  %s | %s | %s | %s | %d words" % (r["writer"], r["publication"], r["date"], r["title"], r["words"]))


if __name__ == "__main__":
    main()
