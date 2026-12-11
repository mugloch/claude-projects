# Music genre sources

A Python script that builds a database of artists and their genres from three sources made for genre tagging. Each artist-genre link carries a strength, so weak or passing links can be filtered out (the problem with the Wikipedia data behind [genre-prototypes](../genre-prototypes)).

| Source | How it's read | Strength of each link |
|---|---|---|
| MusicBrainz | free JSON dump (`artist.tar.xz`) | editor votes |
| Discogs | free masters XML dump | number of the artist's releases in that genre or style |
| Last.fm | API, free key, resumable | listener tag weight (0-100) |

Discogs artists are matched to MusicBrainz through MusicBrainz's Discogs links, not by name. Standard library only; everything goes into `music_genres.sqlite`.

## Use

    python3 music_genre_sources.py musicbrainz artist.tar.xz
    python3 music_genre_sources.py discogs discogs_YYYYMMDD_masters.xml.gz
    python3 music_genre_sources.py lastfm --api-key KEY --limit 20000   # Ctrl+C and rerun to resume
    python3 music_genre_sources.py export
    python3 music_genre_sources.py status

Downloads: MusicBrainz from https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/ (newest folder), Discogs from https://data.discogs.com/, Last.fm key from https://www.last.fm/api/account/create.

## Output of `export`

- `artists.csv`: one row per artist, with country, start year, Discogs and Wikidata IDs, and which sources cover it.
- `artist_genres_by_source.csv`: every source's genres separately, with raw weight and share.
- `artist_genres_combined.csv`: genres merged across sources. Spelling variants merge ("synth-pop" = "Synthpop"), Last.fm tags that aren't genres ("seen live") are dropped, and genres the sources agree on score higher.

Main export options: `--min-sources 2` (only genres two sources agree on), `--min-share` (drop an artist's minor genres, default 0.15), `--min-votes`, `--min-releases`, `--min-lastfm`, `--discogs-styles-only`.

## Licences

MusicBrainz genres and tags: CC BY-NC-SA 3.0 (non-commercial). Discogs dumps: CC0. Last.fm API data: non-commercial, credit Last.fm.
