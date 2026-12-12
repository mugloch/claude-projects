#!/usr/bin/env python3
"""
Pull AcousticBrainz audio features for the bands in a genre roster.

The roster (genre_roster.csv) lists bands chosen from the books, with their
genre, period and position (core, pop edge, extreme edge, ...). This script:

  1. match       finds each band's MusicBrainz artist ID
  2. recordings  lists each band's recordings from MusicBrainz
  3. features    reads the AcousticBrainz feature tables and keeps the rows
                 for those recordings
  4. export      writes CSVs: one row per recording, one per band, with every
                 measure also scored against its genre (z-scores)

AcousticBrainz stopped in 2022 and its live API is offline, so features come
from its final download (June 2022). Nothing released after mid-2022 is in it.
The features are whole-track values: they cannot show contrast between
sections of a song.

------------------------------------------------------------------------------
Steps (run in the folder with your data)

 1. python3 acousticbrainz_roster.py match genre_roster.csv
      Uses music_genres.sqlite from music_genre_sources.py if it is here,
      otherwise asks the MusicBrainz website. Check the bands it lists as
      uncertain; fix any by putting the right ID in roster_matches.csv
      (written by this step) and running:
    python3 acousticbrainz_roster.py match genre_roster.csv --fixes roster_matches.csv

 2. python3 acousticbrainz_roster.py recordings
      About one request a second (MusicBrainz's limit), so expect 10-30
      minutes. Stop any time with Ctrl+C and run again to carry on.

 3. Download the three files (about 3 GB in total) from
      https://data.metabrainz.org/pub/musicbrainz/acousticbrainz/dumps/acousticbrainz-lowlevel-features-20220623/
    then:
    python3 acousticbrainz_roster.py features acousticbrainz-lowlevel-features-20220623-*.tar.zst
      Each file takes a few minutes; they are read without unpacking.
      Reading .zst needs one of: Python 3.14+, `pip3 install zstandard`,
      or the zstd command (macOS: `brew install zstd`).

 4. python3 acousticbrainz_roster.py export --drop-live
      By default keeps one version of each song (the one with the most
      AcousticBrainz submissions, dated by the song's earliest release), leaves
      out bands with fewer than 10 songs from the positions, and leaves out the
      two tuning measures. Writes five CSVs:
        recording_features.csv  one row per recording, with within-genre z-scores
        band_features.csv       one row per band (median of its recordings)
        band_positions.csv      each band's distance from its genre's centre,
                                which trait it emphasises most, its
                                "magnification" (how far beyond the centre in the
                                genre's own direction: the extreme edge), how far
                                it sits sideways, and which other genre it leans
                                towards; each also measured against the
                                genre's bands of the same era, since
                                positions are relative to their time
        genre_eras.csv          how each genre's centre moved, decade by decade
        genre_trends.csv        change in each feature per decade, per genre and
                                period (does the genre "increase in Xness"?)
------------------------------------------------------------------------------

Standard library only (apart from the .zst note above).
"""

import argparse
import csv
import io
import json
import math
import os
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tarfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

DB = "roster_features.sqlite"
GENRE_DB = "music_genres.sqlite"
MB_ROOT = os.environ.get("MB_API_ROOT", "https://musicbrainz.org/ws/2/")
USER_AGENT = "genre-case-studies/1.0 ( https://github.com/mugloch/claude-projects )"

SCHEMA = """
CREATE TABLE IF NOT EXISTS roster (
    artist TEXT PRIMARY KEY, genre TEXT, period TEXT, position TEXT,
    named_by TEXT, key_recordings TEXT);
CREATE TABLE IF NOT EXISTS matches (
    artist TEXT PRIMARY KEY, mbid TEXT, mb_name TEXT, how TEXT, sure INTEGER);
CREATE TABLE IF NOT EXISTS recordings (
    rec_mbid TEXT, artist TEXT, title TEXT, length_s REAL, first_release TEXT,
    is_key INTEGER, PRIMARY KEY (rec_mbid, artist));
CREATE TABLE IF NOT EXISTS rec_done (artist TEXT PRIMARY KEY, n INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS features (
    rec_mbid TEXT, source TEXT, submission TEXT, feature TEXT, value TEXT,
    PRIMARY KEY (rec_mbid, source, submission, feature));
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
"""


def connect():
    db = sqlite3.connect(DB, timeout=60)
    db.executescript(SCHEMA)
    return db


def progress(msg):
    sys.stderr.write("\r" + msg + " " * 10)
    sys.stderr.flush()


def norm(s):
    """Loose form of a name or title for matching."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = s.replace("&", " and ")
    s = re.sub(r"\(.*?\)|\[.*?\]", " ", s)          # drop "(remastered)", "[live]"
    s = re.sub(r"^the\s+", "", s.strip())
    return re.sub(r"[^a-z0-9]+", "", s)


# --------------------------------------------------------------------------
# MusicBrainz web service

_last = [0.0]


def mb_get(path, params):
    """GET from the MusicBrainz API, at most one request a second, with retries."""
    params = dict(params, fmt="json")
    url = MB_ROOT + path + "?" + urllib.parse.urlencode(params)
    delay = 2
    for _ in range(8):
        wait = 1.1 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError, OSError, ValueError):
            pass                         # network dropped (e.g. laptop asleep): retry
        time.sleep(delay)
        delay = min(delay * 2, 120)
    return None


# --------------------------------------------------------------------------
# 1. match

def cmd_match(a):
    db = connect()
    with open(a.roster, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    db.executemany("INSERT OR REPLACE INTO roster VALUES (?,?,?,?,?,?)",
                   [(r["artist"].strip(), r["genre"], r["period"], r["position"],
                     r.get("named_by", ""), r.get("key_recordings", "")) for r in rows])
    db.commit()

    fixes = {}
    if a.fixes:
        with open(a.fixes, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("mbid", "").strip():
                    fixes[r["artist"].strip()] = r["mbid"].strip()

    local = None
    if os.path.exists(GENRE_DB):
        local = sqlite3.connect(GENRE_DB)
        print("Using %s for artist IDs where possible." % GENRE_DB)

    for i, r in enumerate(rows, 1):
        name = r["artist"].strip()
        progress("Matching %d / %d: %s" % (i, len(rows), name))
        if name in fixes:
            prev = db.execute("SELECT mbid FROM matches WHERE artist=?", (name,)).fetchone()
            if prev and prev[0] != fixes[name]:
                # a corrected ID: forget the recordings fetched for the old one,
                # so the recordings step fetches this artist again
                db.execute("DELETE FROM recordings WHERE artist=?", (name,))
                db.execute("DELETE FROM rec_done WHERE artist=?", (name,))
                print("\n  %s: ID changed, recordings will be fetched again." % name)
            db.execute("INSERT OR REPLACE INTO matches VALUES (?,?,?,?,?)",
                       (name, fixes[name], name, "fixed by hand", 1))
            db.commit()
            continue
        old = db.execute("SELECT sure FROM matches WHERE artist=?", (name,)).fetchone()
        if old and not a.redo:
            continue
        hit = None
        if local:
            cands = [c for c in local.execute(
                "SELECT mbid, name, mb_votes FROM artists WHERE name = ? COLLATE NOCASE", (name,))]
            if not cands:
                cands = [c for c in local.execute("SELECT mbid, name, mb_votes FROM artists")
                         if norm(c[1]) == norm(name)] if a.slow_local else []
            if cands:
                cands.sort(key=lambda c: -(c[2] or 0))
                sure = len(cands) == 1 or (cands[0][2] or 0) > 2 * (cands[1][2] or 0)
                hit = (cands[0][0], cands[0][1], "local database", int(sure))
        if not hit:
            data = mb_get("artist", {"query": 'artist:"%s"' % name, "limit": 5}) or {}
            cands = [c for c in data.get("artists", []) if norm(c.get("name")) == norm(name)]
            if cands:
                top = cands[0]
                sure = int(top.get("score", 0) >= 95 and
                           (len(cands) == 1 or cands[1].get("score", 0) < top.get("score", 0) - 10))
                hit = (top["id"], top["name"], "MusicBrainz search", sure)
        if hit:
            db.execute("INSERT OR REPLACE INTO matches VALUES (?,?,?,?,?)", (name,) + hit)
        else:
            db.execute("INSERT OR REPLACE INTO matches VALUES (?,?,?,?,?)",
                       (name, None, None, "not found", 0))
        db.commit()
    progress("\n")

    out = a.fixes or "roster_matches.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["artist", "mbid", "musicbrainz_name", "how", "sure", "check_at"])
        for name, mbid, mbn, how, sure in db.execute(
                "SELECT m.artist, m.mbid, m.mb_name, m.how, m.sure FROM matches m "
                "JOIN roster r USING (artist) ORDER BY m.sure, r.genre, m.artist"):
            w.writerow([name, mbid or "", mbn or "", how, "yes" if sure else "CHECK",
                        "https://musicbrainz.org/artist/%s" % mbid if mbid else
                        "https://musicbrainz.org/search?type=artist&query=" + urllib.parse.quote(name)])
    unsure = db.execute("SELECT artist, how FROM matches WHERE sure=0").fetchall()
    print("Matched %d of %d bands. Written to %s." %
          (db.execute("SELECT COUNT(*) FROM matches WHERE mbid IS NOT NULL").fetchone()[0], len(rows), out))
    if unsure:
        print("Please check these (marked CHECK in the file):")
        for n, how in unsure:
            print("  - %s (%s)" % (n, how))


# --------------------------------------------------------------------------
# 2. recordings

def cmd_recordings(a):
    db = connect()
    todo = db.execute("""SELECT m.artist, m.mbid, r.key_recordings FROM matches m JOIN roster r USING (artist)
                         LEFT JOIN rec_done d USING (artist)
                         WHERE m.mbid IS NOT NULL AND (d.artist IS NULL OR d.status != 'ok')""").fetchall()
    if not todo:
        print("All bands done. (Run `match` first if nothing has been matched.)")
        return
    try:
        for i, (artist, mbid, keys) in enumerate(todo, 1):
            keyset = {norm(k) for k in (keys or "").split(";") if k.strip()}
            offset, total, n = 0, None, 0
            while total is None or offset < total:
                progress("Recordings %d / %d: %s (%d so far)" % (i, len(todo), artist, n))
                data = mb_get("recording", {"artist": mbid, "limit": 100, "offset": offset})
                if data is None:
                    db.execute("INSERT OR REPLACE INTO rec_done VALUES (?,?,?)", (artist, n, "error"))
                    break
                total = data.get("recording-count", 0)
                recs = data.get("recordings", [])
                db.executemany("INSERT OR REPLACE INTO recordings VALUES (?,?,?,?,?,?)",
                               [(r["id"], artist, r.get("title"),
                                 (r.get("length") or 0) / 1000 or None,
                                 r.get("first-release-date") or None,
                                 int(norm(r.get("title")) in keyset)) for r in recs])
                n += len(recs)
                offset += 100
                if not recs or (a.max_per_band and n >= a.max_per_band):
                    break
            else:
                pass
            if total is not None and data is not None:
                db.execute("INSERT OR REPLACE INTO rec_done VALUES (?,?,?)", (artist, n, "ok"))
            db.commit()
    except KeyboardInterrupt:
        print("\nStopped. Run the same command again to carry on.")
    db.commit()
    progress("\n")
    print("%d recordings listed for %d bands." % (
        db.execute("SELECT COUNT(DISTINCT rec_mbid) FROM recordings").fetchone()[0],
        db.execute("SELECT COUNT(*) FROM rec_done WHERE status='ok'").fetchone()[0]))


# --------------------------------------------------------------------------
# 3. features

def open_zst(path):
    """Return a readable binary stream of the decompressed file, and a closer."""
    try:
        from compression import zstd                      # Python 3.14+
        f = zstd.open(path, "rb")
        return f, f.close
    except ImportError:
        pass
    try:
        import zstandard                                  # pip3 install zstandard
        raw = open(path, "rb")
        f = zstandard.ZstdDecompressor().stream_reader(raw, read_size=1 << 20)
        return f, lambda: (f.close(), raw.close())
    except ImportError:
        pass
    if shutil.which("zstd"):
        p = subprocess.Popen(["zstd", "-dc", path], stdout=subprocess.PIPE)
        return p.stdout, lambda: (p.stdout.close(), p.wait())
    sys.exit("Can't read .zst files here. Install one of: Python 3.14+, "
             "`pip3 install zstandard`, or the zstd command (macOS: brew install zstd).")


def text_lines(f):
    """Decode a binary stream into text lines without needing it to be seekable."""
    rest = b""
    while True:
        chunk = f.read(1 << 20)
        if not chunk:
            break
        lines = (rest + chunk).split(b"\n")
        rest = lines.pop()
        for ln in lines:
            yield ln.decode("utf-8", "replace") + "\n"
    if rest:
        yield rest.decode("utf-8", "replace")


def iter_csv_streams(path):
    """Yield (member name, text stream) for each CSV in a .tar.zst / .tar / .csv(.zst)."""
    if path.endswith(".zst"):
        raw, close = open_zst(path)
    else:
        raw, close = open(path, "rb"), None
    try:
        if ".tar" in os.path.basename(path):
            with tarfile.open(fileobj=raw, mode="r|") as tar:
                for m in tar:
                    if m.isfile() and m.name.endswith(".csv"):
                        yield m.name, text_lines(tar.extractfile(m))
        else:
            yield os.path.basename(path), text_lines(raw)
    finally:
        if close:
            close()
        else:
            raw.close()


def cmd_features(a):
    db = connect()
    wanted = {r for (r,) in db.execute("SELECT DISTINCT rec_mbid FROM recordings")}
    if not wanted:
        sys.exit("No recordings yet: run `match` and `recordings` first.")
    print("Looking for %d recordings." % len(wanted))
    for path in a.dumps:
        source = re.sub(r"\.(tar\.zst|tar|csv\.zst|csv)$", "",
                        os.path.basename(path)).rsplit("-", 1)[-1]   # lowlevel / rhythm / tonal
        db.execute("DELETE FROM features WHERE source=?", (source,))
        kept = seen = 0
        for member, stream in iter_csv_streams(path):
            reader = csv.reader(stream)
            header = next(reader)
            low = [h.strip().lower() for h in header]
            try:
                mcol = next(i for i, h in enumerate(low) if h in ("mbid", "recording_mbid", "gid", "recording_id"))
            except StopIteration:
                mcol = next((i for i, h in enumerate(low) if "mbid" in h), None)
            if mcol is None:
                sys.exit("Couldn't find the recording ID column in %s. Columns: %s" % (member, header))
            scol = next((i for i, h in enumerate(low) if "offset" in h or "submission" in h), None)
            feats = [i for i in range(len(header)) if i not in (mcol, scol)]
            batch = []
            for row in reader:
                seen += 1
                if len(row) > mcol and row[mcol] in wanted:
                    sub = row[scol] if scol is not None else "0"
                    batch.extend((row[mcol], source, sub, header[i], row[i]) for i in feats if i < len(row))
                    kept += 1
                if seen % 500000 == 0:
                    progress("%s: read %s rows, kept %d" % (source, format(seen, ","), kept))
                    db.executemany("INSERT OR REPLACE INTO features VALUES (?,?,?,?,?)", batch)
                    batch = []
            db.executemany("INSERT OR REPLACE INTO features VALUES (?,?,?,?,?)", batch)
            db.commit()
        progress("%s: read %s rows, kept %d\n" % (source, format(seen, ","), kept))
        db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", ("dump_" + source, os.path.basename(path)))
        db.commit()
    have = db.execute("SELECT COUNT(DISTINCT rec_mbid) FROM features").fetchone()[0]
    print("Features found for %d of %d recordings." % (have, len(wanted)))


# --------------------------------------------------------------------------
# 4. export

def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def song_key(title):
    """Title without bracketed or dashed suffixes such as (Live), [2012 Remaster] or - Single Version."""
    t = (title or "").lower()
    t = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", t)
    t = re.sub(r"\s+-\s+.*$", "", t)
    return norm(t)


def cmd_export(a):
    db = connect()
    roster = {r[0]: r for r in db.execute(
        "SELECT artist, genre, period, position, named_by FROM roster")}
    # Key recordings are re-checked against the current roster here, so editing
    # key_recordings in the roster CSV (and re-running `match`) is enough; the
    # recordings don't need to be fetched again.
    keysets = {r[0]: {norm(k) for k in (r[1] or "").split(";") if k.strip()}
               for r in db.execute("SELECT artist, key_recordings FROM roster")}

    # average numeric features over submissions; keep the most common text value (key, scale)
    vals = defaultdict(lambda: defaultdict(list))
    for rec, feat, v in db.execute("SELECT rec_mbid, feature, value FROM features"):
        vals[rec][feat].append(v)
    feat_names = sorted({f for d in vals.values() for f in d})
    numeric = [f for f in feat_names if all(num(v) is not None for d in vals.values() for v in d.get(f, []))]

    def summarise(vs, f):
        if f in numeric:
            return statistics.fmean(num(v) for v in vs)
        return max(set(vs), key=vs.count)

    rows = []
    for rec, artist, title, length, first, is_key in db.execute(
            "SELECT rec_mbid, artist, title, length_s, first_release, is_key FROM recordings ORDER BY artist, first_release"):
        is_key = int(norm(title) in keysets.get(artist, set()))
        if rec not in vals or artist not in roster:
            continue
        if a.key_only and not is_key:
            continue
        g = roster[artist]
        f = {k: summarise(v, k) for k, v in vals[rec].items()}
        rows.append(dict(rec_mbid=rec, artist=artist, genre=g[1], period=g[2], position=g[3],
                         title=title, year=(first or "")[:4], length_s=length, is_key=is_key,
                         submissions=max(len(v) for v in vals[rec].values()), **f))

    if a.drop_live:
        rows = [r for r in rows if not re.search(r"\b(live|demo|remix|edit|version|session)\b",
                                                 r["title"] or "", re.I)]

    # One version per song. MusicBrainz lists many recordings of the same song
    # (live versions, reissues, compilation edits), often with plain titles, and
    # each carries its own, later, release date. Keep the version with the most
    # AcousticBrainz submissions (usually the original studio recording) and date
    # the song by the earliest release of any of its versions.
    if not a.all_versions:
        songs = defaultdict(list)
        for r in rows:
            songs[(r["artist"], song_key(r["title"]))].append(r)
        kept = []
        for versions in songs.values():
            years = [int(v["year"]) for v in versions if str(v["year"]).isdigit()]
            best = max(versions, key=lambda v: (v["submissions"], -(int(v["year"]) if str(v["year"]).isdigit() else 9999)))
            best = dict(best)
            best["year"] = str(min(years)) if years else best["year"]
            best["is_key"] = max(v["is_key"] for v in versions)
            best["versions"] = len(versions)
            kept.append(best)
        print("One version per song: %d recordings -> %d songs." % (len(rows), len(kept)))
        rows = kept

    # within-genre z-scores, using one value per band (median of its recordings)
    # so prolific bands don't dominate the genre's average
    band_med = defaultdict(dict)
    by_band = defaultdict(list)
    for r in rows:
        by_band[r["artist"]].append(r)
    for band, rs in by_band.items():
        for f in numeric:
            xs = [r[f] for r in rs if r.get(f) is not None]
            if xs:
                band_med[band][f] = statistics.median(xs)
    gstats = {}
    for genre in {roster[b][1] for b in by_band}:
        bands = [b for b in by_band if roster[b][1] == genre]
        for f in numeric:
            xs = [band_med[b][f] for b in bands if f in band_med[b]]
            if len(xs) >= 3:
                sd = statistics.pstdev(xs)
                gstats[(genre, f)] = (statistics.fmean(xs), sd or None)

    def z(genre, f, x):
        m = gstats.get((genre, f))
        return round((x - m[0]) / m[1], 3) if m and m[1] and x is not None else ""

    os.makedirs(a.out_dir, exist_ok=True)
    base = ["artist", "genre", "period", "position", "title", "year", "length_s", "is_key",
            "submissions", "versions", "rec_mbid"]
    texts = [f for f in feat_names if f not in numeric]
    p1 = os.path.join(a.out_dir, "recording_features.csv")
    with open(p1, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(base + texts + numeric + ["z_" + f for f in numeric])
        for r in rows:
            w.writerow([r.get(c, "") for c in base] + [r.get(f, "") for f in texts] +
                       [round(r[f], 5) if r.get(f) is not None else "" for f in numeric] +
                       [z(r["genre"], f, r.get(f)) for f in numeric])

    p2 = os.path.join(a.out_dir, "band_features.csv")
    with open(p2, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["artist", "genre", "period", "position", "named_by", "recordings_with_features",
                    "key_recordings_with_features"] + ["median_" + f for f in numeric] +
                   ["z_" + f for f in numeric])
        for band in sorted(by_band, key=lambda b: (roster[b][1], roster[b][2], b)):
            g = roster[band]
            rs = by_band[band]
            w.writerow([band, g[1], g[2], g[3], g[4], len(rs), sum(r["is_key"] for r in rs)] +
                       [round(band_med[band][f], 5) if f in band_med[band] else "" for f in numeric] +
                       [z(g[1], f, band_med[band].get(f)) for f in numeric])
        missing = [b for b in roster if b not in by_band]

    print("Wrote %s (%d recordings) and %s (%d bands)." % (p1, len(rows), p2, len(by_band)))
    profile = [f for f in numeric if f not in set(a.exclude)]
    few = sorted(b for b in band_med if len(by_band[b]) < a.min_songs)
    if few:
        print("Left out of band_positions and genre_eras (fewer than %d songs with features): %s"
              % (a.min_songs, ", ".join(few)))
    band_med = {b: v for b, v in band_med.items() if b not in few}
    # Each band's era: the median year of the key recordings the books name, when
    # at least two of them have features; otherwise the lower quartile of its song
    # years. The lower quartile marks a band's main period better than the median,
    # which long careers and late archive releases pull years too late.
    band_year = {}
    for band, rs in by_band.items():
        keys = [int(r["year"]) for r in rs if r["is_key"] and str(r["year"]).isdigit()]
        ys = sorted(int(r["year"]) for r in rs if str(r["year"]).isdigit())
        if len(keys) >= 2:
            band_year[band] = statistics.median(keys)
        elif ys:
            band_year[band] = ys[(len(ys) - 1) // 4]
    write_positions(os.path.join(a.out_dir, "band_positions.csv"), roster, band_med, gstats, profile, a.lean_min,
                    band_year, a.era_window, a.era_min,
                    os.path.join(a.out_dir, "genre_eras.csv"))
    write_trends(os.path.join(a.out_dir, "genre_trends.csv"), rows, profile, a.min_trend)
    if missing:
        print("No features found for %d bands: %s" % (len(missing), ", ".join(sorted(missing))))


def write_positions(path, roster, band_med, gstats, feats, lean_min=0.5,
                    band_year=None, era_window=5, era_min=4, eras_path=None):
    """Place each band relative to its genre's centre.

    Every band is a point (one value per feature: the median of its recordings),
    standardised across all bands. A genre's centre is the average of its bands.
    A genre's "own direction" points from the middle of all genres to that
    genre's centre: the way the genre differs from the others. Each band's
    offset from its genre centre is then split into:

      magnification  how far it goes beyond the centre in the genre's own
                     direction (positive = more of what makes the genre itself;
                     the extreme or "black hole" edge)
      sideways       how far it sits off that line
      leans_towards  the other genre whose centre lies most in the direction of
                     the band's offset (an edge towards another genre); only given
                     when the band sits at least lean_min standard deviations off
                     its genre's own line and the direction matches reasonably well
                     (cosine of at least 0.3), so small random offsets are not reported

    distance_from_centre (root mean square of the within-genre z-scores) and
    most_emphasised (the feature furthest from the genre average) follow Cope's
    idea that a central band balances the core traits evenly while subgenres
    "emphasise certain of those devices and play down others".

    Positions are relative to their time, so each band is also placed against
    its era: the centre of the genre's bands whose era (median release year of
    their key recordings) is within era_window years of its own, including the
    band itself. A band that was extreme in 1987 can sit near the centre of the
    genre as a whole once later bands have gone further. The era is worked out
    from release years, not from the roster's "period" column, which for some
    genres names subgenres rather than times. Era columns are left blank when
    fewer than era_min bands fall in the window.

      offset_from_genre_centre  distance from the whole genre's centre, in the
                                same units as the era measure (standard
                                deviations across all bands, averaged over
                                features), so the two can be compared
      offset_from_era_centre    the same distance from the era's centre
      magnification_in_era      magnification measured from the era's centre,
                                in the genre's own direction
      era_most_emphasised         the feature furthest from the era's average

    genre_eras.csv shows how each genre's centre moved, decade by decade: how
    far that decade's bands sit from the whole genre's centre, how far along the
    genre's own direction (positive = the genre's bands of that decade were
    more like the genre itself), and the feature that moved most.
    """
    bands = [b for b in band_med if sum(f in band_med[b] for f in feats) >= max(3, len(feats) // 2)]
    genres = sorted({roster[b][1] for b in bands})
    use = [f for f in feats if sum(f in band_med[b] for b in bands) >= 3]
    if not bands or not use:
        print("Not enough data for band_positions.csv.")
        return
    # standardise each feature across bands, giving each genre equal weight in the mean
    gm = {f: statistics.fmean(statistics.fmean(band_med[b][f] for b in bands
                                               if roster[b][1] == g and f in band_med[b])
                               for g in genres if any(roster[b][1] == g and f in band_med[b] for b in bands))
          for f in use}
    sd = {f: statistics.pstdev([band_med[b][f] for b in bands if f in band_med[b]]) or 1.0 for f in use}
    vec = {b: {f: (band_med[b][f] - gm[f]) / sd[f] for f in use if f in band_med[b]} for b in bands}
    centre = {}
    for g in genres:
        members = [b for b in bands if roster[b][1] == g]
        centre[g] = {f: statistics.fmean(vec[b][f] for b in members if f in vec[b])
                     for f in use if any(f in vec[b] for b in members)}

    def dot(x, y):
        return sum(x[k] * y[k] for k in x if k in y)

    def norm(x):
        return math.sqrt(dot(x, x))

    def rms(x):
        return math.sqrt(statistics.fmean(v * v for v in x.values())) if x else 0.0

    band_year = band_year or {}

    def era_vals(b, g, u, off):
        """Position of band b against the centre of its genre's bands of the same era."""
        y = band_year.get(b)
        if y is None:
            return ["", "", round(rms(off), 3), "", "", "", ""]
        peers = [p for p in bands if roster[p][1] == g and p in band_year and abs(band_year[p] - y) <= era_window]
        if len(peers) < era_min:
            return [int(y), len(peers), round(rms(off), 3), "", "", "", ""]
        ec = {f: statistics.fmean(vec[p][f] for p in peers if f in vec[p])
              for f in use if any(f in vec[p] for p in peers)}
        eoff = {f: vec[b][f] - ec[f] for f in vec[b] if f in ec}
        top = max(eoff, key=lambda f: abs(eoff[f])) if eoff else ""
        emag = round(dot(eoff, u), 3) if u else ""
        return [int(y), len(peers), round(rms(off), 3), round(rms(eoff), 3), emag,
                top, round(eoff[top], 3) if top else ""]

    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["artist", "genre", "period", "position", "distance_from_centre", "most_emphasised",
                    "most_emphasised_z", "magnification", "sideways", "leans_towards", "lean_strength",
                    "era_year", "era_bands", "offset_from_genre_centre", "offset_from_era_centre",
                    "magnification_in_era", "era_most_emphasised", "era_most_emphasised_sd",
                    "features_used"])
        for b in sorted(bands, key=lambda b: (roster[b][1], roster[b][2], b)):
            g = roster[b][1]
            zs = {f: (band_med[b][f] - gstats[(g, f)][0]) / gstats[(g, f)][1]
                  for f in use if f in band_med[b] and gstats.get((g, f)) and gstats[(g, f)][1]}
            dist = math.sqrt(statistics.fmean(v * v for v in zs.values())) if zs else None
            top = max(zs, key=lambda f: abs(zs[f])) if zs else ""
            off = {f: vec[b][f] - centre[g][f] for f in vec[b] if f in centre[g]}
            own = centre[g]
            mag = side = lean = strength = ""
            u = {f: v / norm(own) for f, v in own.items()} if len(genres) > 1 and norm(own) > 1e-9 else None
            era = era_vals(b, g, u, off)
            if u:
                mag = dot(off, u)
                side = math.sqrt(max(norm(off) ** 2 - mag ** 2, 0.0))
                best = None
                for h in genres:
                    if h == g:
                        continue
                    d = {f: centre[h][f] - centre[g][f] for f in centre[g] if f in centre[h]}
                    if norm(d) > 1e-9 and norm(off) > 1e-9:
                        cos = dot(off, d) / (norm(off) * norm(d))
                        if best is None or cos > best[1]:
                            best = (h, cos)
                if best and best[1] >= 0.3 and side >= lean_min:
                    lean, strength = best[0], round(best[1], 3)
                mag, side = round(mag, 3), round(side, 3)
            w.writerow([b, g, roster[b][2], roster[b][3], round(dist, 3) if dist is not None else "",
                        top, round(zs[top], 3) if top else "", mag, side, lean, strength] + era + [len(off)])
    print("Wrote %s (%d bands, %d features: %s)." % (path, len(bands), len(use), ", ".join(use)))
    if eras_path:
        write_eras(eras_path, bands, genres, roster, vec, centre, band_year or {}, use)


def write_eras(path, bands, genres, roster, vec, centre, band_year, use):
    """How each genre's centre moved, decade by decade (bands grouped by era)."""
    def dot(x, y):
        return sum(x[k] * y[k] for k in x if k in y)
    out = []
    for g in genres:
        own = centre[g]
        n = math.sqrt(dot(own, own))
        u = {f: v / n for f, v in own.items()} if len(genres) > 1 and n > 1e-9 else None
        dec = defaultdict(list)
        for b in bands:
            if roster[b][1] == g and b in band_year:
                dec[int(band_year[b]) // 10 * 10].append(b)
        for d in sorted(dec):
            ms = dec[d]
            c = {f: statistics.fmean(vec[b][f] for b in ms if f in vec[b])
                 for f in use if any(f in vec[b] for b in ms)}
            shift = {f: c[f] - own[f] for f in c if f in own}
            top = max(shift, key=lambda f: abs(shift[f])) if shift else ""
            out.append([g, "%ds" % d, len(ms),
                        round(math.sqrt(statistics.fmean(v * v for v in shift.values())), 3) if shift else "",
                        round(dot(shift, u), 3) if u else "", top, round(shift[top], 3) if top else "",
                        "; ".join(sorted(ms))])
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["genre", "decade", "bands", "shift_from_genre_centre", "shift_in_genre_direction",
                    "feature_moved_most", "feature_shift_sd", "band_names"])
        w.writerows(out)
    print("Wrote %s (%d genre decades)." % (path, len(out)))


def write_trends(path, rows, feats, min_n):
    """Change in each feature over time, per genre and per genre period.

    Tests the idea that a genre must "increase in Xness" over time. The slope is
    the change per decade, in the feature's own units and in genre standard
    deviations; r is the correlation with release year. Uses each recording's
    first release year, so prolific bands weigh more.
    """
    groups = defaultdict(list)
    for r in rows:
        if r.get("year", "").isdigit():
            groups[(r["genre"], "all periods")].append(r)
            groups[(r["genre"], r["period"])].append(r)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["genre", "period", "feature", "recordings", "first_year", "last_year",
                    "change_per_decade", "change_per_decade_sd", "r"])
        n_out = 0
        for (g, p), rs in sorted(groups.items()):
            for f in feats:
                pts = [(int(r["year"]), r[f]) for r in rs if r.get(f) is not None]
                if len(pts) < min_n:
                    continue
                xs, ys = [x for x, _ in pts], [y for _, y in pts]
                if len(set(xs)) < 3:
                    continue
                mx, my = statistics.fmean(xs), statistics.fmean(ys)
                sxx = sum((x - mx) ** 2 for x in xs)
                syy = sum((y - my) ** 2 for y in ys)
                sxy = sum((x - mx) * (y - my) for x, y in pts)
                slope = sxy / sxx * 10
                sdy = statistics.pstdev(ys)
                rr = sxy / math.sqrt(sxx * syy) if syy > 0 else 0.0
                w.writerow([g, p, f, len(pts), min(xs), max(xs), round(slope, 5),
                            round(slope / sdy, 3) if sdy else "", round(rr, 3)])
                n_out += 1
    print("Wrote %s (%d trend rows)." % (path, n_out))


def cmd_status(a):
    db = connect()
    q = lambda s: db.execute(s).fetchone()[0]
    print("Bands in roster:            %d" % q("SELECT COUNT(*) FROM roster"))
    print("  matched to MusicBrainz:   %d (%d to check)" % (
        q("SELECT COUNT(*) FROM matches WHERE mbid IS NOT NULL"), q("SELECT COUNT(*) FROM matches WHERE sure=0")))
    print("  recordings listed for:    %d" % q("SELECT COUNT(*) FROM rec_done WHERE status='ok'"))
    print("Recordings listed:          %d" % q("SELECT COUNT(DISTINCT rec_mbid) FROM recordings"))
    print("Recordings with features:   %d" % q("SELECT COUNT(DISTINCT rec_mbid) FROM features"))
    for k, v in db.execute("SELECT key, value FROM meta"):
        print("  %s: %s" % (k, v))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("match", help="find MusicBrainz IDs for the roster's bands")
    s.add_argument("roster")
    s.add_argument("--fixes", help="roster_matches.csv with corrected IDs filled in")
    s.add_argument("--redo", action="store_true", help="match every band again")
    s.add_argument("--slow-local", action="store_true",
                   help="also try loose name matching in the local database (slow)")
    s.set_defaults(func=cmd_match)
    s = sub.add_parser("recordings", help="list each band's recordings")
    s.add_argument("--max-per-band", type=int, default=0, help="stop after this many per band (0 = all)")
    s.set_defaults(func=cmd_recordings)
    s = sub.add_parser("features", help="read the AcousticBrainz feature downloads")
    s.add_argument("dumps", nargs="+")
    s.set_defaults(func=cmd_features)
    s = sub.add_parser("export", help="write the CSV files")
    s.add_argument("--out-dir", default=".")
    s.add_argument("--key-only", action="store_true", help="only the key recordings named in the roster")
    s.add_argument("--drop-live", action="store_true",
                   help="leave out recordings whose titles say live, demo, remix, edit, version or session")
    s.add_argument("--min-songs", type=int, default=10,
                   help="bands with fewer songs than this are left out of band_positions (default %(default)s)")
    s.add_argument("--all-versions", action="store_true",
                   help="keep every recorded version of a song (default: one per song, see export notes)")
    s.add_argument("--exclude", nargs="*", default=["tuning_frequency", "tuning_equal_tempered_deviation"],
                   help="features to leave out of band_positions and genre_trends (default: both tuning measures, "
                        "which mostly record tape speed and transfers rather than the music)")
    s.add_argument("--lean-min", type=float, default=0.5,
                   help="minimum sideways distance (in SDs) before a lean towards another genre is reported (default %(default)s)")
    s.add_argument("--era-window", type=int, default=5,
                   help="a band's era peers are the genre's bands within this many years of it (default %(default)s)")
    s.add_argument("--era-min", type=int, default=4,
                   help="fewest bands in an era window before era positions are given (default %(default)s)")
    s.add_argument("--min-trend", type=int, default=30,
                   help="minimum recordings for a trend row (default %(default)s)")
    s.set_defaults(func=cmd_export)
    s = sub.add_parser("status", help="show progress")
    s.set_defaults(func=cmd_status)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
