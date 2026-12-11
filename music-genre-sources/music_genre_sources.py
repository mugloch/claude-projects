#!/usr/bin/env python3
"""
Build a database of artists and their genres from three sources that are
designed for genre tagging, each with a weight so weak or passing links can be
filtered out:

  MusicBrainz  genres voted on by editors          weight = number of votes
  Discogs      genres and styles of each release   weight = number of releases (masters)
  Last.fm      tags applied by listeners           weight = Last.fm's 0-100 tag weight

MusicBrainz and Discogs are read from their free data dumps (fast, complete,
no account needed). Last.fm has no dump, so it is fetched through its API with
a free API key, one artist at a time, and can be stopped and resumed.

Standard library only, no installs needed. Everything goes into one SQLite file.

------------------------------------------------------------------------------
Steps (run in this order, in the folder where you keep the data)

 1. MusicBrainz. Download artist.tar.xz from the newest folder at
      https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/
    then run
      python3 music_genre_sources.py musicbrainz artist.tar.xz

 2. Discogs. Download the newest discogs_YYYYMMDD_masters.xml.gz from
      https://data.discogs.com/
    then run
      python3 music_genre_sources.py discogs discogs_YYYYMMDD_masters.xml.gz

 3. Last.fm. Get a free API key at https://www.last.fm/api/account/create
    then run (stop any time with Ctrl+C; run again to carry on)
      python3 music_genre_sources.py lastfm --api-key YOUR_KEY --limit 20000

 4. Export CSVs
      python3 music_genre_sources.py export

 Check progress at any point with
      python3 music_genre_sources.py status
------------------------------------------------------------------------------

Outputs of `export`
  artists.csv                  one row per MusicBrainz artist that has genre data
  artist_genres_by_source.csv  one row per artist / source / genre, with the raw
                               weight and its share of that artist's top weight
  artist_genres_combined.csv   one row per artist / genre, merged across sources
                               (genre names normalised so "Synth-pop" = "synth pop")

Licences: MusicBrainz genres and tags are CC BY-NC-SA 3.0, Discogs dumps are
CC0, and Last.fm API data is for non-commercial use with credit to Last.fm.
"""

import argparse
import csv
import gzip
import json
import os
import re
import sqlite3
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

DEFAULT_DB = "music_genres.sqlite"
LASTFM_ROOT = os.environ.get("LASTFM_API_ROOT", "https://ws.audioscrobbler.com/2.0/")
USER_AGENT = "music-genre-sources/1.0 (personal research script)"

DISCOGS_URL = re.compile(r"discogs\.com/(?:[a-z]{2}/)?artist/(\d+)", re.I)
WIKIDATA_URL = re.compile(r"wikidata\.org/wiki/(Q\d+)", re.I)
DISCOGS_SUFFIX = re.compile(r"\s+\(\d+\)$")   # "Nirvana (2)" -> "Nirvana"
DISCOGS_VARIOUS = {"194", "355"}              # "Various", "Unknown Artist"


# --------------------------------------------------------------------------
# database

SCHEMA = """
CREATE TABLE IF NOT EXISTS artists (
    mbid        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    type        TEXT,
    country     TEXT,
    begin_year  INTEGER,
    discogs_id  TEXT,
    wikidata    TEXT,
    mb_votes    INTEGER DEFAULT 0          -- total genre votes, used for Last.fm order
);
CREATE INDEX IF NOT EXISTS artists_discogs ON artists(discogs_id);

CREATE TABLE IF NOT EXISTS mb_genres (
    mbid   TEXT NOT NULL,
    genre  TEXT NOT NULL,
    votes  INTEGER NOT NULL,
    PRIMARY KEY (mbid, genre)
);

CREATE TABLE IF NOT EXISTS discogs_artists (
    discogs_id  TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    masters     INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS discogs_genres (
    discogs_id  TEXT NOT NULL,
    genre       TEXT NOT NULL,
    kind        TEXT NOT NULL,             -- 'genre' (broad) or 'style' (specific)
    releases    INTEGER NOT NULL,
    PRIMARY KEY (discogs_id, genre, kind)
);

CREATE TABLE IF NOT EXISTS lastfm_tags (
    mbid    TEXT NOT NULL,
    tag     TEXT NOT NULL,
    weight  INTEGER NOT NULL,
    PRIMARY KEY (mbid, tag)
);
CREATE TABLE IF NOT EXISTS lastfm_done (
    mbid        TEXT PRIMARY KEY,
    status      TEXT NOT NULL,             -- 'ok', 'none', 'not_found', 'error'
    matched_by  TEXT,                      -- 'mbid' or 'name'
    fetched_at  TEXT
);

CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
"""


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=NORMAL")
    db.executescript(SCHEMA)
    return db


def set_meta(db, key, value):
    db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (key, str(value)))


def progress(msg):
    sys.stderr.write("\r" + msg + " " * 8)
    sys.stderr.flush()


# --------------------------------------------------------------------------
# MusicBrainz (JSON dump)

def iter_mb_lines(path):
    """Yield JSON lines from artist.tar.xz, or from an extracted mbdump/artist file."""
    if tarfile.is_tarfile(path):
        with tarfile.open(path, "r|*") as tar:          # streamed, never unpacked to disk
            for member in tar:
                if member.isfile() and member.name.rstrip("/").endswith("mbdump/artist"):
                    f = tar.extractfile(member)
                    for line in f:
                        yield line
                    return
        sys.exit("Could not find mbdump/artist inside %s. Is it the artist dump?" % path)
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rb") as f:
        for line in f:
            yield line


def year_of(date):
    m = re.match(r"(\d{4})", date or "")
    return int(m.group(1)) if m else None


def cmd_musicbrainz(args):
    db = connect(args.db)
    if not args.keep:
        db.execute("DELETE FROM mb_genres")
    seen = kept = 0
    artist_rows, genre_rows = [], []

    def flush():
        db.executemany(
            """INSERT INTO artists (mbid, name, type, country, begin_year, discogs_id, wikidata, mb_votes)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(mbid) DO UPDATE SET name=excluded.name, type=excluded.type,
                 country=excluded.country, begin_year=excluded.begin_year,
                 discogs_id=excluded.discogs_id, wikidata=excluded.wikidata,
                 mb_votes=excluded.mb_votes""", artist_rows)
        db.executemany("INSERT OR REPLACE INTO mb_genres VALUES (?,?,?)", genre_rows)
        db.commit()
        artist_rows.clear()
        genre_rows.clear()

    for line in iter_mb_lines(args.dump):
        line = line.strip()
        if not line:
            continue
        seen += 1
        try:
            a = json.loads(line)
        except ValueError:
            continue

        genres = [(g.get("name", "").strip(), int(g.get("count") or 0))
                  for g in a.get("genres") or []]
        genres = [(n, c) for n, c in genres if n and c > 0]

        discogs = wikidata = None
        for rel in a.get("relations") or []:
            url = (rel.get("url") or {}).get("resource", "")
            m = DISCOGS_URL.search(url)
            if m and not discogs:
                discogs = m.group(1)
            m = WIKIDATA_URL.search(url)
            if m and not wikidata:
                wikidata = m.group(1)

        # Artists with no genres are still kept when they link to Discogs, so their
        # Discogs genres can be attached; everyone else without genres is skipped.
        if not genres and not discogs and not args.all_artists:
            if seen % 20000 == 0:
                progress("MusicBrainz: read %d artists, kept %d" % (seen, kept))
            continue

        kept += 1
        country = a.get("country") or ((a.get("area") or {}).get("iso-3166-1-codes") or [None])[0]
        artist_rows.append((a["id"], a.get("name") or "", a.get("type"), country,
                            year_of((a.get("life-span") or {}).get("begin")),
                            discogs, wikidata, sum(c for _, c in genres)))
        genre_rows.extend((a["id"], n, c) for n, c in genres)

        if len(artist_rows) >= 5000:
            flush()
        if seen % 20000 == 0:
            progress("MusicBrainz: read %d artists, kept %d" % (seen, kept))

    flush()
    set_meta(db, "musicbrainz_dump", os.path.basename(args.dump))
    set_meta(db, "musicbrainz_imported", time.strftime("%Y-%m-%d %H:%M"))
    db.commit()
    progress("MusicBrainz: read %d artists, kept %d\n" % (seen, kept))
    n = db.execute("SELECT COUNT(DISTINCT mbid), COUNT(*) FROM mb_genres").fetchone()
    print("MusicBrainz done: %d artists with genres, %d artist-genre votes rows." % n)


# --------------------------------------------------------------------------
# Discogs (masters XML dump)

def cmd_discogs(args):
    db = connect(args.db)
    db.execute("DELETE FROM discogs_genres")
    db.execute("DELETE FROM discogs_artists")
    db.commit()

    counts = Counter()          # (artist_id, genre, kind) -> masters
    totals = Counter()          # artist_id -> masters
    names = {}
    n_masters = 0

    def flush():
        db.executemany(
            """INSERT INTO discogs_genres VALUES (?,?,?,?)
               ON CONFLICT(discogs_id, genre, kind) DO UPDATE SET releases = releases + excluded.releases""",
            [(a, g, k, c) for (a, g, k), c in counts.items()])
        db.executemany(
            """INSERT INTO discogs_artists VALUES (?,?,?)
               ON CONFLICT(discogs_id) DO UPDATE SET masters = masters + excluded.masters""",
            [(a, names.get(a, ""), c) for a, c in totals.items()])
        db.commit()
        counts.clear()
        totals.clear()
        names.clear()

    opener = gzip.open if args.dump.endswith(".gz") else open
    with opener(args.dump, "rb") as f:
        for event, el in ET.iterparse(f, events=("end",)):
            if el.tag != "master":
                continue
            n_masters += 1
            artists = []
            for art in el.findall("./artists/artist"):
                aid = (art.findtext("id") or "").strip()
                if aid and aid not in DISCOGS_VARIOUS:
                    artists.append(aid)
                    names[aid] = DISCOGS_SUFFIX.sub("", (art.findtext("name") or "").strip())
            genres = {g.text.strip() for g in el.findall("./genres/genre") if g.text}
            styles = {s.text.strip() for s in el.findall("./styles/style") if s.text}
            for aid in set(artists):
                totals[aid] += 1
                for g in genres:
                    counts[(aid, g, "genre")] += 1
                for s in styles:
                    counts[(aid, s, "style")] += 1
            el.clear()
            if n_masters % 50000 == 0:
                flush()
                progress("Discogs: read %d masters" % n_masters)
    flush()
    set_meta(db, "discogs_dump", os.path.basename(args.dump))
    set_meta(db, "discogs_imported", time.strftime("%Y-%m-%d %H:%M"))
    db.commit()
    progress("Discogs: read %d masters\n" % n_masters)
    a = db.execute("SELECT COUNT(*) FROM discogs_artists").fetchone()[0]
    linked = db.execute("""SELECT COUNT(*) FROM artists a JOIN discogs_artists d
                           ON a.discogs_id = d.discogs_id""").fetchone()[0]
    print("Discogs done: %d artists. %d of them are linked to a MusicBrainz artist." % (a, linked))
    if not linked:
        print("(Import MusicBrainz too: its links are how Discogs artists are matched up.)")


# --------------------------------------------------------------------------
# Last.fm (API)

def lastfm_call(params, api_key, retries=6):
    params = dict(params, api_key=api_key, format="json")
    url = LASTFM_ROOT + "?" + urllib.parse.urlencode(params)
    delay = 5
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                data = json.loads(e.read().decode("utf-8"))
            except Exception:
                data = None
            if data is None or e.code in (429, 500, 502, 503, 504):
                time.sleep(delay)
                delay = min(delay * 2, 300)
                continue
        except (urllib.error.URLError, TimeoutError, OSError, ValueError):
            # network dropped, e.g. the laptop went to sleep: wait and try again
            time.sleep(delay)
            delay = min(delay * 2, 300)
            continue
        err = data.get("error") if isinstance(data, dict) else None
        if err in (8, 11, 16, 29):                  # temporary failures / rate limit
            time.sleep(delay)
            delay = min(delay * 2, 300)
            continue
        if err in (10, 26):
            sys.exit("\nLast.fm rejected the API key: %s" % data.get("message"))
        return data
    return None


def parse_tags(data, keep):
    tags = (((data or {}).get("toptags") or {}).get("tag")) or []
    if isinstance(tags, dict):
        tags = [tags]
    out = []
    for t in tags:
        name = (t.get("name") or "").strip()
        try:
            w = int(t.get("count") or 0)
        except ValueError:
            w = 0
        if name and w > 0:
            out.append((name.lower(), w))
    return out[:keep]


def cmd_lastfm(args):
    key = args.api_key or os.environ.get("LASTFM_API_KEY")
    if not key:
        sys.exit("Give your Last.fm API key with --api-key, or set LASTFM_API_KEY.")
    db = connect(args.db)
    # Most-documented artists first: MusicBrainz votes, then Discogs release count.
    todo = db.execute("""
        SELECT a.mbid, a.name FROM artists a
        LEFT JOIN discogs_artists d ON a.discogs_id = d.discogs_id
        LEFT JOIN lastfm_done l ON a.mbid = l.mbid
        WHERE l.mbid IS NULL OR (l.status = 'error' AND ?)
        ORDER BY a.mb_votes DESC, COALESCE(d.masters, 0) DESC
        LIMIT ?""", (1 if args.retry_errors else 0, args.limit or -1)).fetchall()
    if not todo:
        print("Nothing left to fetch. (Import MusicBrainz first if you haven't.)")
        return
    print("Fetching Last.fm tags for %d artists, about %d minutes at this pace."
          % (len(todo), len(todo) * 2 * args.delay / 60 + 1))
    done = ok = 0
    try:
        for mbid, name in todo:
            data = lastfm_call({"method": "artist.gettoptags", "mbid": mbid}, key)
            matched = "mbid"
            time.sleep(args.delay)
            # Last.fm's MBIDs are often out of date; fall back to the exact name
            if data is None or data.get("error") == 6 or not parse_tags(data, 1):
                if not args.no_name_fallback:
                    data2 = lastfm_call({"method": "artist.gettoptags", "artist": name,
                                         "autocorrect": 0}, key)
                    time.sleep(args.delay)
                    if data2 is not None and not data2.get("error"):
                        data, matched = data2, "name"
            if data is None:
                status, tags = "error", []
            elif data.get("error"):
                status, tags = "not_found", []
            else:
                tags = parse_tags(data, args.top)
                status = "ok" if tags else "none"
            db.execute("DELETE FROM lastfm_tags WHERE mbid = ?", (mbid,))
            db.executemany("INSERT OR REPLACE INTO lastfm_tags VALUES (?,?,?)",
                           [(mbid, t, w) for t, w in tags])
            db.execute("INSERT OR REPLACE INTO lastfm_done VALUES (?,?,?,?)",
                       (mbid, status, matched if tags else None, time.strftime("%Y-%m-%d %H:%M")))
            done += 1
            ok += status == "ok"
            if done % 25 == 0:
                db.commit()
                progress("Last.fm: %d / %d artists, %d with tags" % (done, len(todo), ok))
    except KeyboardInterrupt:
        print("\nStopped. Run the same command again to carry on.")
    db.commit()
    progress("Last.fm: %d / %d artists, %d with tags\n" % (done, len(todo), ok))


# --------------------------------------------------------------------------
# export

def norm(name):
    """Normalise a genre name so the sources can be compared."""
    s = name.lower().replace("&", " and ").replace("’", "'")
    s = re.sub(r"\brock\s*'?n'?\s*roll\b", "rock and roll", s)
    # Ignore spaces, hyphens and dots so "synth-pop", "synth pop" and "Synthpop"
    # are the same genre.
    return re.sub(r"[\s\-_/.']+", "", s)


def pretty(name):
    """Readable form of a genre name for the combined file."""
    return re.sub(r"\s+", " ", name.replace("_", " ")).strip().lower()


def cmd_export(args):
    db = connect(args.db)
    out = args.out_dir
    os.makedirs(out, exist_ok=True)

    # Vocabulary of real genre names: MusicBrainz's genre list plus Discogs's
    # genres and styles. Last.fm tags outside it ("seen live", "female vocalists",
    # "favourites") are dropped from the combined file.
    vocab = {norm(g) for (g,) in db.execute("SELECT DISTINCT genre FROM mb_genres")}
    vocab |= {norm(g) for (g,) in db.execute("SELECT DISTINCT genre FROM discogs_genres")}

    artists = {r[0]: r for r in db.execute(
        "SELECT mbid, name, type, country, begin_year, discogs_id, wikidata FROM artists")}

    by_source = defaultdict(lambda: defaultdict(dict))   # mbid -> source -> genre -> weight

    for mbid, g, v in db.execute("SELECT mbid, genre, votes FROM mb_genres WHERE votes >= ?",
                                 (args.min_votes,)):
        by_source[mbid]["musicbrainz"][g] = v

    discogs_to_mb = {}
    for mbid, did in db.execute("SELECT mbid, discogs_id FROM artists WHERE discogs_id IS NOT NULL"):
        discogs_to_mb.setdefault(did, mbid)
    kinds = ("style",) if args.discogs_styles_only else ("genre", "style")
    for did, g, kind, n in db.execute(
            "SELECT discogs_id, genre, kind, releases FROM discogs_genres WHERE releases >= ?",
            (args.min_releases,)):
        mbid = discogs_to_mb.get(did)
        if mbid and kind in kinds:
            src = "discogs_" + kind
            by_source[mbid][src][g] = max(n, by_source[mbid][src].get(g, 0))

    for mbid, t, w in db.execute("SELECT mbid, tag, weight FROM lastfm_tags WHERE weight >= ?",
                                 (args.min_lastfm,)):
        by_source[mbid]["lastfm"][t] = w

    # Discogs share is out of the artist's total masters (share of their releases);
    # the other sources are out of the artist's top weight in that source.
    masters = dict(db.execute("SELECT discogs_id, masters FROM discogs_artists"))

    def share(mbid, src, w, weights):
        if src.startswith("discogs"):
            total = masters.get(artists[mbid][5]) or max(weights.values())
            return w / total
        return w / max(weights.values())

    n_long = n_comb = 0
    with open(os.path.join(out, "artist_genres_by_source.csv"), "w", newline="", encoding="utf-8-sig") as f1, \
         open(os.path.join(out, "artist_genres_combined.csv"), "w", newline="", encoding="utf-8-sig") as f2:
        w1, w2 = csv.writer(f1), csv.writer(f2)
        w1.writerow(["mbid", "artist", "source", "genre", "weight", "share", "is_known_genre"])
        w2.writerow(["mbid", "artist", "genre", "score", "n_sources", "sources",
                     "mb_votes", "discogs_releases", "lastfm_weight"])
        for mbid in sorted(by_source, key=lambda m: artists[m][1].lower() if m in artists else ""):
            if mbid not in artists:
                continue
            name = artists[mbid][1]
            comb = defaultdict(dict)        # normalised genre -> source family -> share
            raw = defaultdict(dict)
            label = {}                      # normalised genre -> name to show
            for src, weights in by_source[mbid].items():
                if not weights:
                    continue
                family = "discogs" if src.startswith("discogs") else src
                for g, w in sorted(weights.items(), key=lambda x: -x[1]):
                    s = share(mbid, src, w, weights)
                    known = norm(g) in vocab
                    w1.writerow([mbid, name, src, g, w, round(s, 3), int(known)])
                    n_long += 1
                    if s < args.min_share or (src == "lastfm" and not known):
                        continue
                    key = norm(g)
                    # prefer MusicBrainz's spelling, then Discogs's, then Last.fm's
                    rank = {"musicbrainz": 0, "discogs": 1}.get(family, 2)
                    if key not in label or rank < label[key][0]:
                        label[key] = (rank, pretty(g))
                    comb[key][family] = max(s, comb[key].get(family, 0))
                    raw[key][family] = max(w, raw[key].get(family, 0))
            n_fams = len({("discogs" if s.startswith("discogs") else s)
                          for s, ws in by_source[mbid].items() if ws})
            for g, fams in sorted(comb.items(), key=lambda x: -sum(x[1].values())):
                # Average over every source that has data on this artist, so a genre
                # only one source mentions scores lower than one they all agree on.
                score = sum(fams.values()) / n_fams
                if len(fams) < args.min_sources:
                    continue
                w2.writerow([mbid, name, label[g][1], round(score, 3), len(fams), "+".join(sorted(fams)),
                             raw[g].get("musicbrainz", ""), raw[g].get("discogs", ""),
                             raw[g].get("lastfm", "")])
                n_comb += 1

    with open(os.path.join(out, "artists.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["mbid", "name", "type", "country", "begin_year", "discogs_id", "wikidata",
                    "has_musicbrainz", "has_discogs", "has_lastfm"])
        for mbid in sorted(by_source, key=lambda m: artists[m][1].lower() if m in artists else ""):
            if mbid in artists:
                a = artists[mbid]
                srcs = by_source[mbid]
                w.writerow(list(a) + [int(bool(srcs.get("musicbrainz"))),
                                      int(bool(srcs.get("discogs_genre") or srcs.get("discogs_style"))),
                                      int(bool(srcs.get("lastfm")))])

    print("Wrote %d artists, %d per-source rows and %d combined rows to %s"
          % (sum(1 for m in by_source if m in artists), n_long, n_comb, os.path.abspath(out)))


# --------------------------------------------------------------------------

def cmd_status(args):
    db = connect(args.db)
    q = lambda sql: db.execute(sql).fetchone()[0]
    print("Database: %s" % os.path.abspath(args.db))
    for k, v in db.execute("SELECT key, value FROM meta ORDER BY key"):
        print("  %-22s %s" % (k, v))
    print("MusicBrainz artists stored:   %d" % q("SELECT COUNT(*) FROM artists"))
    print("  with genres:                %d" % q("SELECT COUNT(DISTINCT mbid) FROM mb_genres"))
    print("  linked to Discogs:          %d" % q("SELECT COUNT(*) FROM artists WHERE discogs_id IS NOT NULL"))
    print("Discogs artists:              %d" % q("SELECT COUNT(*) FROM discogs_artists"))
    print("Last.fm artists fetched:      %d" % q("SELECT COUNT(*) FROM lastfm_done"))
    print("  with tags:                  %d" % q("SELECT COUNT(*) FROM lastfm_done WHERE status='ok'"))
    print("  errors (retry with --retry-errors): %d" % q("SELECT COUNT(*) FROM lastfm_done WHERE status='error'"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--db", default=DEFAULT_DB, help="SQLite file (default %(default)s)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("musicbrainz", help="import the MusicBrainz artist JSON dump")
    s.add_argument("dump", help="artist.tar.xz, or the extracted mbdump/artist file")
    s.add_argument("--all-artists", action="store_true",
                   help="also keep artists with no genres and no Discogs link")
    s.add_argument("--keep", action="store_true", help="don't clear earlier MusicBrainz genres first")
    s.set_defaults(func=cmd_musicbrainz)

    s = sub.add_parser("discogs", help="import the Discogs masters XML dump")
    s.add_argument("dump", help="discogs_YYYYMMDD_masters.xml.gz")
    s.set_defaults(func=cmd_discogs)

    s = sub.add_parser("lastfm", help="fetch Last.fm tags for the MusicBrainz artists")
    s.add_argument("--api-key", help="Last.fm API key (or set LASTFM_API_KEY)")
    s.add_argument("--limit", type=int, default=0, help="stop after this many artists (0 = all)")
    s.add_argument("--top", type=int, default=30, help="tags kept per artist (default %(default)s)")
    s.add_argument("--delay", type=float, default=0.25, help="seconds between calls (default %(default)s)")
    s.add_argument("--no-name-fallback", action="store_true",
                   help="only look artists up by MBID, never by name")
    s.add_argument("--retry-errors", action="store_true", help="try failed artists again")
    s.set_defaults(func=cmd_lastfm)

    s = sub.add_parser("export", help="write the CSV files")
    s.add_argument("--out-dir", default=".", help="folder for the CSVs (default: here)")
    s.add_argument("--min-votes", type=int, default=1, help="MusicBrainz: minimum votes (default %(default)s)")
    s.add_argument("--min-releases", type=int, default=2,
                   help="Discogs: minimum releases in a genre/style (default %(default)s)")
    s.add_argument("--min-lastfm", type=int, default=10,
                   help="Last.fm: minimum tag weight, 0-100 (default %(default)s)")
    s.add_argument("--min-share", type=float, default=0.15,
                   help="combined file: drop genres below this share of an artist's "
                        "top weight / releases in a source (default %(default)s)")
    s.add_argument("--min-sources", type=int, default=1,
                   help="combined file: only genres at least this many sources agree on")
    s.add_argument("--discogs-styles-only", action="store_true",
                   help="use Discogs styles only, not its broad genres like 'Rock' or 'Electronic'")
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("status", help="show what's in the database")
    s.set_defaults(func=cmd_status)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
