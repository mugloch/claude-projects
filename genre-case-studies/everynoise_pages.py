#!/usr/bin/env python3
"""
Turn saved Every Noise at Once genre pages into CSV files.

Every Noise at Once (everynoise.com) blocks automated collection, so genre pages
are saved by hand from a browser (File > Save Page As, "Web Page, HTML only" is
enough) and processed with this script. The site has been frozen since December
2023, so the data is a snapshot of Spotify listening as of then.

Each genre page has three sections:
  artists         the genre's artists, placed on the genre's own map
  nearby genres   genres closest to it
  mirror genres   genres furthest from it ("opposites")

For every artist the page gives:
  rank            order on the page (1 = most prominent in the genre)
  font_size       text size in %, which the site scales with prominence
  top, left       position on the genre's map in pixels; on Every Noise maps,
                  higher up (smaller top) = more electric/mechanical, lower =
                  more organic/acoustic; further left = denser and more
                  atmospheric, further right = spikier and bouncier
  example         the sample track the page plays for that artist

Usage:
  python3 everynoise_pages.py "Every Noise at Once - shoegaze.html" ...
  python3 everynoise_pages.py saved_pages_folder/

Writes everynoise_artists.csv and everynoise_genre_links.csv in the current
folder (or --out-dir). Standard library only.
"""

import argparse
import csv
import glob
import html
import os
import re
import sys

ITEM = re.compile(r'<div id="(item|nearbyitem|mirroritem)(\d+)"([^>]*)>([^<]*)', re.S)
STYLE = re.compile(r'color:\s*(#[0-9a-fA-F]{3,6});\s*top:\s*(-?\d+)px;\s*left:\s*(-?\d+)px;\s*font-size:\s*(\d+)%')
TITLE = re.compile(r'title="e\.g\.\s*([^"]*)"')
PAGE_TITLE = re.compile(r'<title>\s*Every Noise at Once\s*-\s*([^<]+?)\s*</title>', re.I)


def genre_name(path, text):
    m = PAGE_TITLE.search(text)
    if m:
        return html.unescape(m.group(1)).strip()
    base = os.path.basename(path)
    base = re.sub(r"\.html?$", "", base, flags=re.I)
    return re.sub(r"^Every Noise at Once\s*-\s*", "", base).strip()


def parse(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    genre = genre_name(path, text)
    artists, links = [], []
    for kind, num, attrs, label in ITEM.findall(text):
        s = STYLE.search(attrs)
        if not s:
            continue
        color, top, left, size = s.group(1), int(s.group(2)), int(s.group(3)), int(s.group(4))
        name = html.unescape(label).strip()
        ex = TITLE.search(attrs)
        example = html.unescape(ex.group(1)) if ex else ""
        if kind == "item":
            artists.append(dict(genre=genre, rank=int(num), artist=name, font_size=size,
                                top=top, left=left, color=color, example=example))
        else:
            links.append(dict(genre=genre, relation="nearby" if kind == "nearbyitem" else "mirror",
                              rank=int(num), other_genre=name, font_size=size))
    return genre, artists, links


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+", help="saved .html pages or folders containing them")
    p.add_argument("--out-dir", default=".")
    a = p.parse_args()
    files = []
    for x in a.paths:
        files += sorted(glob.glob(os.path.join(x, "*.htm*"))) if os.path.isdir(x) else [x]
    # skip browser asset folders and the "._" files macOS adds to zip archives
    files = [f for f in files if "_files" not in f and not os.path.basename(f).startswith("._")]
    all_a, all_l, seen = [], [], set()
    for f in files:
        g, arts, links = parse(f)
        if not arts:
            print("  skipped (no artists found): %s" % f, file=sys.stderr)
            continue
        if g in seen:
            print("  skipped (genre already read): %s" % f, file=sys.stderr)
            continue
        seen.add(g)
        print("  %-28s %4d artists, %2d nearby, %2d mirror genres" % (
            g, len(arts), sum(l["relation"] == "nearby" for l in links),
            sum(l["relation"] == "mirror" for l in links)))
        all_a += arts
        all_l += links
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "everynoise_artists.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, ["genre", "rank", "artist", "font_size", "top", "left", "color", "example"])
        w.writeheader()
        w.writerows(all_a)
    with open(os.path.join(a.out_dir, "everynoise_genre_links.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, ["genre", "relation", "rank", "other_genre", "font_size"])
        w.writeheader()
        w.writerows(all_l)
    print("Wrote %d artist rows and %d genre links from %d pages." % (len(all_a), len(all_l), len(files)))


if __name__ == "__main__":
    main()
