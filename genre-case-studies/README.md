# Genre case studies

Data tools for the genre case studies (shoegaze, house, dub and reggae, metal), built on prototype theory: each genre has a centre, a pop edge and an extreme edge. The methodology, rosters and readings live in the Claude Doc "Genre case studies: methodology".

| File | What it is |
|---|---|
| `genre_roster.csv` | 106 bands chosen from the books (34 shoegaze, 50 metal, 10 house, 12 reggae), with genre, period, position (core, pop edge, extreme edge...), the source and page, key recordings, and timed listening examples |
| `acousticbrainz_roster.py` | Matches the roster to MusicBrainz, lists each band's recordings, pulls their AcousticBrainz features from the June 2022 download, and writes per-recording and per-band CSVs with within-genre z-scores, plus `band_positions.csv` (distance from the genre centre, most emphasised trait, magnification along the genre's own direction, lean towards another genre, each also measured against the genre's bands of the same era), `genre_eras.csv` (how each genre's centre moved decade by decade) and `genre_trends.csv` (change per decade, per genre and period) |
| `roster_tag_scores.py`, `roster_tag_scores.csv` | Scores each roster band on how strongly MusicBrainz, Discogs and Last.fm tag it with its own genre (run on the CSVs from `music_genre_sources.py export`: `python3 roster_tag_scores.py genre_roster.csv FOLDER`). Measures leaning towards other genres, not centrality; lists every band picked from namesakes so it can be checked |
| `everynoise_pages.py` | Turns genre pages saved by hand from Every Noise at Once (frozen December 2023) into `everynoise_artists.csv` (artist, rank, prominence, map position per genre) and `everynoise_genre_links.csv` (nearby and opposite genres) |
| `everynoise_artists.csv`, `everynoise_genre_links.csv` | Output for 166 genres (17 shoegaze-related, 48 house, techno and rave, 53 metal, 30 rock, alternative, post-rock, britpop and new wave, 18 reggae, dub and ska): 21,679 artist entries |

## Use

    python3 acousticbrainz_roster.py match genre_roster.csv
    python3 acousticbrainz_roster.py recordings
    python3 acousticbrainz_roster.py features acousticbrainz-lowlevel-features-20220623-*.tar.zst
    python3 acousticbrainz_roster.py export --drop-live

Feature files: https://data.metabrainz.org/pub/musicbrainz/acousticbrainz/dumps/acousticbrainz-lowlevel-features-20220623/ (about 3 GB). Reading `.zst` needs Python 3.14+, `pip3 install zstandard`, or the `zstd` command.

Limits: AcousticBrainz stopped in 2022 (nothing newer), its features are whole-track values, and the low-level CSVs hold only loudness, dynamic complexity, MFCC, tempo, danceability, onset rate, key and tuning.

Related: [music-genre-sources](../music-genre-sources) gathers genre tags from MusicBrainz, Discogs and Last.fm.

## Results

`results-2026-12-12/`: AcousticBrainz band positions, band features, genre eras and trends from the first full run, run with one version per song and the tuning measures left out, with Lee Perry and Scientist re-matched by hand (the per-recording file is not included because of its size). The figures in the methodology doc come from these files.

## Site

`site/genre-positions.html`: interactive dot chart of band positions (magnification) by the books' roster positions, for each genre, against the whole genre or the band's own era. Self-contained page; data from `results-2026-12-12/band_positions.csv`.

## Review pilot

`rbp_pages.py` reads Rock's Backpages pages saved from a browser and writes `reviews_index.csv` (metadata, shareable) and `reviews_text.jsonl` (full texts: copyrighted, kept local and never committed). `review-pilot/pilot_references.csv` holds the coded references from the first batch (three 1991-92 reviews of Loveless), one row per reference with a short evidence quote. The schema is described in the methodology doc's Review pilot tab.
