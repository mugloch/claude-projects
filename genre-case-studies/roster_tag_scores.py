#!/usr/bin/env python3
"""
Score each roster band on how strongly MusicBrainz, Discogs and Last.fm tag it
with its own genre, using the CSVs written by `music_genre_sources.py export`.

For each band in genre_roster.csv:
  1. Find it in artists.csv by name. Where several artists share the name (Ride,
     Death, Venom), prefer the one that all three sources cover, then the one
     whose genres best fit the roster genre.
  2. For each source, take the strongest share of any of the genre's own labels
     (shoegaze; any "... metal", thrash, grindcore, NWOBHM, djent; any "...
     house"; reggae or dub). Labels are matched within each source separately,
     because the sources spell genres differently (Discogs "Thrash" against
     "thrash metal") and the combined file keeps those as separate labels.
  3. own_genre_score = the mean of those shares over the sources that cover the
     band (0 to 1). For reggae a separate dub_score is also given.

What the score measures: how unambiguously the band is labelled as the genre,
not how central it is. A band at an extreme edge that does not lean towards any
other genre scores high; a band that leans towards another genre (the hard rock
edge of metal, the dream pop edge of shoegaze) scores low.

Usage:
  python3 roster_tag_scores.py genre_roster.csv FOLDER_WITH_EXPORT_CSVS
Writes roster_tag_scores.csv (or --out). Standard library only.
"""

import argparse
import csv
import os
import re
import statistics
import sys
import unicodedata
from collections import defaultdict

csv.field_size_limit(sys.maxsize)

OWN = {
    "shoegaze": lambda g: g == "shoegaze",
    "metal": lambda g: "metal" in g or g in ("nwobhm", "grindcore", "thrash", "djent", "goregrind", "deathgrind"),
    "house": lambda g: "house" in g,
    "reggae": lambda g: "reggae" in g or "dub" in g,
}
# words that suggest a candidate artist belongs to the roster genre (to pick among namesakes)
FAMILY = {
    "shoegaze": ["shoegaze", "dream pop", "noise pop", "indie", "alternative"],
    "metal": ["metal", "hard rock", "rock", "grind", "thrash"],
    "house": ["house", "electronic", "techno", "disco", "dance", "garage"],
    "reggae": ["reggae", "dub", "roots", "dancehall", "ska"],
}
# roster names that the databases spell differently
ALIASES = {"Lee “Scratch” Perry": "Lee Perry"}
GENERIC = {"rock", "pop", "electronic", "alternative", "indie", "alternative rock", "indie rock",
           "metal", "heavy metal", "house", "reggae", "dub"}


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
    s = re.sub(r"^the ", "", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def read(path):
    return csv.DictReader(open(path, encoding="utf-8-sig", newline=""))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("roster")
    p.add_argument("folder", help="folder with artists.csv, artist_genres_by_source.csv, artist_genres_combined.csv")
    p.add_argument("--out", default="roster_tag_scores.csv")
    a = p.parse_args()

    roster = list(read(a.roster))
    want = {key(r["artist"]): r for r in roster}
    alias = {key(k): key(v) for k, v in ALIASES.items()}

    cands = defaultdict(list)
    for row in read(os.path.join(a.folder, "artists.csv")):
        k = alias.get(key(row["name"]), key(row["name"]))
        if k in want:
            cands[k].append(row)
    ids = {c["mbid"] for cs in cands.values() for c in cs}
    print("Candidates found for %d of %d roster bands; reading genre files..." % (len(cands), len(want)))

    comb, bysrc = defaultdict(list), defaultdict(list)
    for row in read(os.path.join(a.folder, "artist_genres_combined.csv")):
        if row["mbid"] in ids:
            comb[row["mbid"]].append(row)
    for row in read(os.path.join(a.folder, "artist_genres_by_source.csv")):
        if row["mbid"] in ids:
            bysrc[row["mbid"]].append(row)

    out = []
    for k, r in want.items():
        g = r["genre"]
        best = None
        for c in cands.get(k, []):
            n_src = sum(int(c.get(f) or 0) for f in ("has_musicbrainz", "has_discogs", "has_lastfm"))
            fit = sum(float(x["score"]) for x in comb[c["mbid"]] if any(f in x["genre"] for f in FAMILY[g]))
            rank = (n_src, fit, len(comb[c["mbid"]]))
            if best is None or rank > best[0]:
                best = (rank, c)
        if not best:
            out.append([g, r["period"], r["artist"], r["position"]] + [""] * 12 + ["not found", 0])
            continue
        c = best[1]
        m = c["mbid"]
        own = OWN[g]
        share, label = {}, {}
        for x in bysrc[m]:
            fam = "discogs" if x["source"].startswith("discogs") else x["source"]
            gl = x["genre"].lower()
            if own(gl) and float(x["share"]) > share.get(fam, -1):
                share[fam], label[fam] = float(x["share"]), x["genre"]
        score = round(statistics.fmean(share.values()), 3) if share else 0.0
        dub = ""
        if g == "reggae":
            dub = round(max([float(x["score"]) for x in comb[m] if "dub" in x["genre"]], default=0.0), 3)
        ranked = sorted(comb[m], key=lambda x: -float(x["score"]))
        others = [x["genre"] for x in ranked if not own(x["genre"]) and x["genre"] not in GENERIC]
        out.append([g, r["period"], r["artist"], r["position"], score, dub,
                    share.get("musicbrainz", ""), share.get("discogs", ""), share.get("lastfm", ""),
                    "; ".join("%s: %s" % (f, label[f]) for f in sorted(label)),
                    ", ".join("%s %.2f" % (x["genre"], float(x["score"])) for x in ranked[:5]),
                    ", ".join(others[:4]), m, c["name"], c["country"], c["begin_year"],
                    "sure" if len(cands[k]) == 1 else "picked from %d namesakes" % len(cands[k]),
                    best[0][0]])

    with open(a.out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["genre", "period", "artist", "position", "own_genre_score", "dub_score",
                    "musicbrainz_share", "discogs_share", "lastfm_share", "own_labels_used",
                    "top_genres_combined", "other_specific_genres", "mbid", "matched_name", "country",
                    "begin_year", "match", "sources_covering"])
        w.writerows(out)
    missing = [r[2] for r in out if r[16] == "not found"]
    print("Wrote %s (%d bands)." % (a.out, len(out)) + (" Not found: " + ", ".join(missing) if missing else ""))
    for r in out:
        if r[16].startswith("picked"):
            print("  check: %-22s -> %s (%s, %s), %s" % (r[2], r[13], r[14], r[15], r[16]))


if __name__ == "__main__":
    main()
