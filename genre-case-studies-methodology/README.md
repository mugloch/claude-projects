# Methodology

# Genre case studies: methodology

Dec 11, 2026 · @Scott McLaughlin

## Purpose and teaching context

The project builds case studies that show why some artists sit at the centre of a genre and others at its edge, for teaching music undergraduates. It follows Eleanor Rosch's prototype theory: a genre is organised around typical examples, not a fixed list of rules.

Students should be able to trace every claim back to its source. Each case study cites the data and readings it uses, and says which claims come from data and which from close listening.

## Methodology statement

This is an exploratory, case-study method, not a rigorous survey of a whole field. Case studies are chosen partly because good data and writing exist for them, so the selection is opportunistic.

- **Data availability shapes the questions.** Genres and artists with rich tag data, audio features and analytical writing are over-represented. Well-documented does not mean representative.
- **Tags are judgements, not facts.** MusicBrainz, Discogs and Last.fm genre labels record what editors, sellers and listeners say. They measure how a genre is perceived, not how the music sounds.
- **Fame biases the centre.** Artists we think of as central are often central because of pop crossover. Niche genres are favoured because this bias is smaller there.
- **Many defining features cannot be measured at scale.** Groove, rhythmic pocket, microtiming and vocal inflection need close listening on a few tracks. Large-scale measures find candidates; close analysis explains them.
- **Whole-track summaries flatten music.** Most available audio features are averages over a track, so how a track unfolds over time is lost unless it is analysed frame by frame.
- **Scholarship varies in kind.** Much writing on these genres is cultural history rather than musical analysis. Insider writing is still valuable for showing which features matter within the genre.

**First-hand knowledge is a source with its own position.** For shoegaze, the lead researcher grew up with the genre and played in it. That knowledge is detailed but partial. The case study sets it beside published views and data, and points out where they disagree rather than resolving the disagreement.

**Averages can contradict a genre's character.** In shoegaze, sections of one song can differ greatly in noisiness. A whole-track average can hide the contrast that defines the music, so noisiness and similar measures are taken section by section.

**Overall approach.** Analytical books and articles on each genre are used to set out the consensus view of its characteristics, and how they changed over time. That consensus is the starting model. It is then tested against:

- audio features (AcousticBrainz and frame-by-frame analysis);
- genre tags (MusicBrainz, Discogs, Last.fm);
- reviews and critical writing, read for how the genre is described;
- first-hand knowledge, treated as a positioned source;
- close listening, with timed examples, covering groove and inflection;
- practitioners' own accounts, such as interviews about equipment and production.

Caution: books tend to focus on canonical artists, so the consensus may already carry the fame bias described above.

**Books decide which bands belong to a genre.** After the problems with the Wikipedia data, genre membership is not taken from tags. The analytical books and articles supply the list of canonical bands and characteristics for each genre. Where they say so, they also mark which bands were core and which were more experimental. Only then are AcousticBrainz and MusicBrainz data pulled for those bands, so the data is known to describe the right artists. The fame bias in this choice is accepted and acknowledged: the sources are few, and we work with what exists.

**Core and edge as pop versus experimental.** In practice, the books' distinction between mainstream and experimental bands is used as a proxy for core and edge. This matches the pop direction described under Core concepts.

**Genres are studied in time snapshots.** A genre's characteristics change over its lifespan, so bands and measures are grouped into periods, for example first-wave and revival shoegaze, rather than pooled across the whole history.

**Positions are relative to their time.** A band's position describes where it stood against its genre at a given moment, not for ever. Anthrax were an extreme edge of 1980s metal; against today's metal, which has generally grown more extreme (except where pop elements creep in), they sit nearer the centre. Elflein makes the same point about Metallica and Megadeth (p. 300). So the roster's positions are read as "as of" their period, and every visualisation shows when a position applies. The audio analysis gives each band two positions: one against the genre as a whole, and one against the genre's bands of its own era. A band's era is the median release year of its key recordings, and its era peers are the genre's roster bands within five years of it. The roster's "period" column is not used for this, because for metal it names subgenres (thrash, nu metal) rather than times. A separate table shows how each genre's centre moved decade by decade, which tests the "increase in Xness" idea directly. Era positions need at least four bands in the window, so thinly covered decades get none.

**Canon and current focus are two layers.** The books give the capital-C Canon, formed over decades and fixed when they were written; listening data (Every Noise, Last.fm) gives current focus, which skews modern and popular. Visualisations show both and label which is which. Movement from current focus into the Canon is itself a subject: shoegaze moved from panned to canonical between 1991 and the 2000s, and today's listener-prominent bands may or may not follow. Listener data often gives the Canon a heritage label of its own while the plain genre name goes to current focus: classic house and chicago house beside house, old school thrash beside thrash metal, old school dancehall beside dancehall, progressive metal beside a newer prog metal. The heritage label is a sign of canonisation in listening. The reverse also happens: an old word reused by a new scene, as with "rave" (1990s) and "techno rave" (2020s), which share no artists. Every Noise shows what is listened to together now, not descent, so lineage appears in it only where the site has named a historical category (proto-techno, proto-metal); otherwise lineage comes from the books.

**Genre tags measure leaning, not centrality.** For each roster band, roster\_tag\_scores.py takes how strongly MusicBrainz, Discogs and Last.fm each tag the band with its own genre, and averages them (0 to 1). In metal the books' extreme edge scores highest (mean 0.96), then the core (0.86), the pop edge (0.67), the founders (0.41) and the hard rock edge (0.25). So the score does not find the centre: an extreme band that leans towards no other genre is labelled more unambiguously than the balanced centre. What it does find is the sideways direction in our model: bands that lean towards another genre (hard rock, dream pop, disco) score low. Tag strength is therefore read alongside the audio measures, which can separate magnification from leaning, and never as a measure of typicality on its own.

**Limits of the tag data.** (1) Name collisions: where Last.fm was looked up by name, a band can pick up a namesake's tags; the 1970s Detroit proto-punk band Death carries "death metal" tags for this reason. The roster script picks among namesakes using source coverage and genre fit, and lists every case it picked so it can be checked by hand. (2) Coverage: the Last.fm collection covered the 20,000 most-listened artists, so canonical but less-played artists have no Last.fm tags; none of the house roster does. (3) Engineers and producers: tags attach to artists' own releases, so dub engineers known mainly through credits on others' records (Errol Thompson, Sylvan Morris) are tagged "reggae" but hardly "dub".

**AcousticBrainz: problems found in the first run, and the fixes.** (1) Many versions per song: MusicBrainz lists live versions, reissues and compilation edits as separate recordings, often with plain titles (Black Sabbath have 29 recordings of "Paranoid"), and each carries its own later release date. This pulled bands' dates decades late (Black Sabbath's median year came out as 1996) and let prolific live catalogues outweigh studio work. The export now keeps one version per song, the one with the most AcousticBrainz submissions (the 1970 "Paranoid" has 332, the others 1–32), dated by the song's earliest release: 31,711 recordings become 14,929 songs. (2) Era: a band's era is the median year of the key recordings the books name, where at least two matched; otherwise the lower quartile of its song years, because the median is pulled late by long careers and archive releases. (3) Tuning: both tuning measures are left out. They mostly record tape speed and transfer (67% of reggae bands and 40% of house bands sit at the measure's lowest value), not musical choices. (4) Thin data: bands with fewer than 10 songs are left out of positions (Jesse Saunders, Peech Boys, Larry Levan, Sylvan Morris), and two dub artists were first matched to the wrong MusicBrainz entries (Lee Perry, Scientist) and were re-matched by hand; hand fixes were not being saved by the script, which is now corrected. Engineers and DJs (Sylvan Morris, Errol Thompson, Larry Levan) are poorly served by artist-based data, as with the tags.

**What the audio positions can and cannot show.** Six whole-track features remain: loudness, tempo, danceability, dynamic complexity, a timbre summary (the first MFCC) and onset rate. A genre's own direction is how it differs from the other three genres in the study, so "magnification" means more of what separates, say, metal from shoegaze, house and reggae. With only four genres, leans are crude: metal and shoegaze are each other's nearest neighbour, so a metal band that is less metal than average "leans to shoegaze", which means towards guitar rock in general. Distortion, dissonance and riff content, which the metal literature treats as central, are not among the features; they need the full low-level data.

**Typicality as average or as ideal.** In the audio data the band nearest a genre's average is often not the band the books treat as its prototype. Slowdive, the books' shoegaze archetype, sit far from the average because they are magnified: more shoegaze than the average shoegaze band. Cognitive psychology has a name for this: categories can be graded by an ideal rather than by central tendency (Barsalou 1985, "Ideals, central tendency, and frequency of instantiation as determinants of graded structure in categories"; worth reading and checking against our use). Our positions report both: distance from the average, and magnification towards the ideal.

## Core concepts

An artist's distance from a genre's centre can point in three different directions, and each tells a different story.

- **Prototype (centre).** The artists who best match what the genre's members usually have in common.
- **Edge towards another genre.** The artist mixes in characteristics typical of a neighbouring genre, so it may sit at the centre of that one. This was the focus of the earlier genre map.
- **Pop edge.** Pop is treated as an approach rather than a genre: hooks, verse-chorus structure, vocals up front, shorter tracks. The same pop direction can be measured inside every genre. Example: Frankie Knuckles at the centre of house, Disclosure towards pop.
- **Extreme ("black hole") edge.** The artist intensifies the genre's own characteristics so far that even fans can find it too much. It leans towards no other genre. Example: dub (King Tubby) beyond the centre of reggae, while Bob Marley sits towards pop.

The extreme edge links to mannerism, where later generations focus on a genre's features until those features are all that happens. It has theoretical support in Barsalou's ideal-based categories and in the peak-shift (caricature) effect, where exaggerated features can seem more typical than the real thing.

To measure the two kinds of edge, each artist's distance from the centre is split into two parts: one pointing towards other genres, and one pointing further along the genre's own direction.

## Genre theory behind the method

The genre theory literature supports a centre-and-edge model, and adds four refinements: prototypes are agreed by communities, centres are set by insiders, a genre's practice comes before its name, and the extreme edge can be read as an unbalanced emphasis on core traits.

| Idea | Source | What it means for this project |
| --- | --- | --- |
| **Prototypes plus conventions.** Prototypes and family resemblances matter for how individuals recognise a genre, but "crucial resemblances are established by convention": a community has to agree on them and pass them on | Fabbri (2012), pp. 180–181, 186 | Rosch's prototype theory stays as the starting point, but a prototype is treated as a community agreement, traced through books and reviews, not just a cluster of audio features |
| **Center collectivities.** Genres are founded in "center collectivities": core artists, critics, producers and fans who define a canon. Holt warns: "look beyond them and not blindly accept their hegemonic discourses" | Holt (2007), pp. 20–21 | The books-first roster is a record of the center collectivity's view. The audio data and reviews are how we look beyond it |
| **Mainstream dialectics.** Once established, a genre negotiates its boundary with the mainstream; rock "ate into the markets of other genres until it finally lost some of its genre identity", and core groups fight "pop" versions and "sellouts" | Holt (2007), pp. 24–25 | Theoretical basis for the pop edge, and for the Traits going mainstream case study |
| **Experimental dialectic.** Osborn recasts Holt's idea for song form: conventional music follows the verse-chorus paradigm and ends on the chorus; experimental music challenges those conventions, and its innovations are later absorbed into the mainstream | Osborn (2010), pp. 28–35 | A tested version of the pop versus experimental axis we use as a proxy for core and edge. Its form measures (section structure, endings) can be applied to tracks |
| **Core and periphery codes.** Cope's model of metal: core codes present in all metal, peripheral codes that mark subgenres. The New Wave of British Heavy Metal is described as "magnifying" Black Sabbath's styles. With "variable coding", a mainstream metal band balances the core devices evenly, while subgenres weight some of them more heavily | Cope (2010), pp. 4, 104, 120, 133–134; Kennedy (2017), pp. 122–125 | A close match for the extreme ("black hole") edge: an unbalanced magnification of core traits, rather than a move towards another genre. Kennedy's caution: the model ignores influences from outside the genre, such as punk on blast beats |
| **Origins are named in hindsight.** Genres work by citation: each new work refers to a model it is helping to create, so "the attempt to establish a prototypical example of a genre that functions as a point of origin" is always retrospective | Brackett (2016), pp. 12–13 | Supports "the originator is not the prototype" in shoegaze, and the Genre spin-offs case study |
| **Practice comes before naming.** "Some of the most relevant conventions defining a genre tend to operate before a name for the genre is agreed upon"; naming then makes conventions visible and creates new ones | Fabbri (2012), p. 187 | Explains shoegaze, techno and post-rock being named after their sounds existed |
| **Critics reward resistance to success.** Jazz critics celebrated artists for "the recalcitrance of their recordings with respect to mainstream success": symbolic capital against economic capital | Brackett (2016), pp. 151–152 | The canon can lean against popularity as well as towards it, so fame bias can run both ways. This bears on the extreme edge: "too pure" artists may be canonised by critics but less popular |
| **Crossover.** Movement between categories both reinforces and undermines genre boundaries | Brackett (2016), p. 26 | Pop-edge artists are where boundaries are tested |
| **Style versus genre.** Style is the replication of musical traits across a body of music; genre adds extramusical factors. Few studies "ferret out the component parts of a given genre through an analysis of a sizable body of repertoire" (Bowman) | Braae (2020), ch. 15, pp. 225–238 | Our audio measures describe style; books, reviews and tags describe genre. The project responds directly to Bowman's call |

**Two patterns now seen across several genres.**

- **The originator is rarely the prototype.** My Bloody Valentine in shoegaze (McGonigal; Pinkard), Black Sabbath in metal (Hudson 2021, ¶5.2.4) and Venom in black metal (Smialek 2015, p. 30) all started a genre without being its most typical member. This fits Brackett's point that origins are chosen in hindsight.
- **Extreme edges intensify over time.** Metal fans expect the genre to "increase in Xness" (Berger and Fales, quoted in Swallow and Herbst 2022, p. 352); Cope describes repeated "magnifying" of core traits. Both support treating the extreme edge as a direction of travel, not just a position.

## Data sources

| Source | What it gives | Limits |
| --- | --- | --- |
| [MusicBrainz](https://musicbrainz.org/doc/MusicBrainz_Database/Download) | Genres voted on by editors, with vote counts | Genres are CC BY-NC-SA (non-commercial); many artists have few votes |
| [Discogs](https://data.discogs.com/) | Genres and styles on every release; count of releases per style | Tags describe releases, not artists; sellers' categories |
| [Last.fm](https://www.last.fm/api) | Listener tags with weights | Many tags aren't genres ("seen live"); must credit Last.fm |
| [AcousticBrainz](https://acousticbrainz.org/) | Audio features for MusicBrainz recordings: timbre, rhythm, tonality, loudness | Frozen dataset; almost all features are whole-track averages |
| [Raveform](https://mir-aidj.github.io/raveform/) | About 1,400 dance tracks with hand-marked beats and sections (buildup, breakdown, drop) | Mostly techno and trance; house is a smaller share |
| Wikipedia and Wikidata (earlier map) | Genre tags and article mentions | Unreliable: passing mentions count as genre membership; superseded |

Genre data for the first three is gathered by the `music_genre_sources.py` script, backed up in the claude-projects repository.

**Every Noise at Once** ([everynoise.com](https://everynoise.com/)) adds a fourth kind of evidence: genres defined by listener behaviour. Glenn McDonald built it at The Echo Nest and Spotify from 2013. It maps about 6,300 genres, each with its own map of artists and sample tracks.

- **What it shows.** A genre counts as real when listeners cluster around it: "the fact that there's a cluster of listening means that the genre is a real thing, even though I might have made up the name" ([Spotify for Artists, 2018](https://artists.spotify.com/blog/how-spotify-discovers-the-genres-of-tomorrow)). Genre positions come from averaged audio features: "organic" at the bottom and "mechanical and electric" at the top; "denser and more atmospheric" on the left and "spikier and bouncier" on the right.
- **How we use it.** As a check on the book-based rosters (does a band appear in the matching Every Noise genre?), and on genre boundaries, since it separates shoegaze, nu gaze, blackgaze and dream pop, and splits metal into hundreds of micro-genres. Genre pages are saved by hand from a browser and then processed; the site blocks automated collection. Country- and city-based genres (german shoegaze, swedish progressive metal, uk house) are not collected, on the assumption that an important band appears both in its country's list and in the main list for its genre. One exception was kept: Birmingham metal, because it holds metal's founders. The cost: bands that are prominent in one country's scene but not internationally will be under-represented. National scene names are still counted where the naming itself is the subject, as in the "-gaze" suffix paragraph.
- **Limits.** Frozen since December 2023, when McDonald was laid off and lost access to Spotify's data ([TechCrunch, 2024](https://techcrunch.com/2024/02/12/every-noise-shut-down-spotify-layoffs)). The method was never fully published and rests on Spotify's proprietary data, so it is evidence of how listening clusters, not a citable musical definition. Its "edge" playlists mean artists below a popularity threshold, not stylistically peripheral artists: a useful contrast with our use of "edge".

The site's own introduction, ["How We Understand Music Genres"](https://everynoise.com/EverynoiseIntro.pdf) (The Echo Nest, 7 June 2013), adds detail from when the map had almost 500 genres:

- **Genres combine data with editorial judgement.** Editors chose names ("neo soul" rather than "nu soul") and decided when there was enough data for a genre to exist. Genres are not forced into a taxonomy and may overlap.
- **Artists are assigned automatically** and can belong to any number of genres. They join or leave as their prominence changes, and rankings can update daily.
- **Centrality is calculated.** Each genre gets a centrality score: "rock" was the most central genre and "skweee" the least. Central genres such as rock hold more artists, peripheral ones such as jug band fewer. This is centrality among genres, the level above our centrality within a genre.
- **The map is a projection.** Internally the system used ten dimensions and two separate measures of genre similarity; the two-dimensional map has been flipped once. The authors call it an attempt that is "uneven, idiosyncratic, and incomplete".

## Measures and normalisation

Every measure is scored against the artist's own genre: how far it sits from that genre's average, relative to the genre's spread. So "few chords" means few for that genre, not few overall.

Candidate measures for the pop direction, from AcousticBrainz and metadata:

- **Loudness and dynamic complexity:** pop tends to be louder and more compressed.
- **Track length.**
- **Danceability and tempo.**
- **Harmonic density:** chord change rate, number of distinct chords and key strength. The pop position is probably in the middle, not at one extreme, so it must be read against each genre's centre.

**Excluded: vocal or instrumental.** In mostly instrumental genres there is almost no spread to compare against, so one vocal track would look wildly extreme. It is kept only as a note on individual case studies.

**Fame check:** each genre's prototype is built twice, once from well-known artists and once from obscure ones. The gap between the two shows how much pop crossover shapes the perceived centre.

**Canon score.** A band's importance within a genre is estimated from the writing, not from praise, which reviews tend to exaggerate. Two counts are combined: how many books and articles name the band, and how often other bands' reviews use it as a reference point ("sounds like Slowdive"). Being the yardstick is a strong sign of centrality. The canon score is then compared with genre tag votes and audio data. Where the books tell one story and the data another, the difference is logged as a finding.

## Close listening and scholarship

Close listening covers what large-scale data cannot: groove, rhythmic pocket, microtiming, vocal inflection and production detail. It is done on a few tracks per case study, chosen from candidates that the data flags.

Analytical writing from within each genre shows which features insiders treat as central, and how variation in them matters. Each case study records which claims rest on data, which on close listening and which on published analysis.

Books to obtain as PDFs: Michael Veal, *Dub: Soundscapes and Shattered Songs in Jamaican Reggae*; Robert Walser, *Running with the Devil*; Mark Butler, *Unlocking the Groove*.

## Comparable methodologies

These studies take approaches close to ours or usefully different. Each entry says how its method differs.

- **[Hillier, "Considering Genre in Metal Music"](https://digitalspace.bradfordcollege.ac.uk/10633466/wp-content/uploads/sites/568/2025/01/ConsideringGenreinMetalMusicFINAL.pdf) (Metal Music Studies, 2020).** Defines metal subgenres mainly by musical features, using a five-part model: pitch, timbre, form, rhythm and aesthetics. *Difference:* it aims at a taxonomy with clear subgenre definitions; we treat genres as graded categories with a centre and edges. He does accept a core-and-periphery view, with "bands or albums that are indisputable and form the core of the genre" (p. 6), and maps subgenres as a "genre web" rather than a family tree.
- **[Coggins, "Questions of genre in drone metal"](https://bura.brunel.ac.uk/handle/2438/19438) (Metal Music Studies, 2016).** Treats genre as a constellation shaped by how listeners talk about it and experience it, not only by sound. *Difference:* it works from discourse and listener experience; we start from tags and audio measures, then use writing to interpret them.
- **[Vendryes, "Versions, Dubs and Riddims"](https://dj.dancecult.net/index.php/dancecult/article/download/678/692) (Dancecult, 2015).** A history of dub that uses Discogs album counts by decade and country as evidence. *Similarity:* it uses Discogs data, as we do. *Difference:* it counts output over time; we use the data to place artists within a genre.
- **[Garza, "Transcending Time (Feels)"](https://mtosmt.org/issues/mto.21.27.1/mto.21.27.1.garza.html) (Music Theory Online, 2021).** Sorts metal riffs into six types and cymbal patterns into four, from close analysis. *Difference:* a typology built from listening, not data; its categories could be used to code tracks in our close-listening stage.
- **[Kim et al., Raveform](https://transactions.ismir.net/articles/288/files/69e5eecf0612b.pdf) (TISMIR, 2026).** Hand-annotates beats and functional sections of dance tracks taken from DJ mixes. *Difference:* it describes the structure of tracks; it makes no claim about which tracks are typical of a genre. Its tracks come from DJ mixes, so they reflect what DJs play.

**Shoegaze**

- **[Blake, "Timbre as Differentiation in Indie Music"](https://mtosmt.org/issues/mto.12.18.2/mto.12.18.2.blake.php) (Music Theory Online, 2012).** Reads timbre through phenomenology and descriptive adjectives (full, distorted, digestible), with My Bloody Valentine's "Only Shallow" as a case study. *Difference:* it describes how timbre is experienced in listening; we try to measure timbre and compare it within a genre.
- **[Halligan, "Shoegaze as the Third Wave"](https://salford-repository.worktribe.com/output/1432414/shoegaze-as-the-third-wave-affective-psychedelic-noise-c-1965-1991) (in *Resonances: Noise and Contemporary Music*, Bloomsbury, 2013).** Links 1960s psychedelia, acid house and shoegaze through the bodily effect of noise, drone and repetition. *Difference:* a critical and cultural reading across eras; we compare artists within one genre.
- **[Deruty, Meredith and Lattner, "The evolution of inharmonicity and noisiness in contemporary popular music"](https://arxiv.org/pdf/2408.08127) (Journal of New Music Research, 2023).** Measures noisiness and inharmonicity in about 30,000 popular tracks from 1961 to 2022. *Similarity:* audio measures at scale, close to ours. *Difference:* it tracks change across popular music as a whole, not positions within a genre. Its noisiness measure could suit shoegaze.
- **Pinkard, *Shoegaze* (33⅓ Genre series, Bloomsbury, 2024).** An oral history from interviews with members of Chapterhouse, Slowdive, Moose and Lush, plus journalists. *Similarity:* insider testimony, like our first-hand knowledge. *Difference:* it gathers recollection, not analysis or data.

**From the books**

- **Elflein, *Schwermetallanalysen* (2010).** Builds metal's canon from 68 "best of" lists in 24 sources (books, magazines, websites), counting both total mentions and the number of separate sources, so that no single source dominates (pp. 62–85). *Similarity:* this is very close to our planned canon score, and a direct model for it. *Difference:* he uses the canon to choose bands for close analysis of a single "musical language"; we use it to place bands between a centre and its edges. He also draws on Byrnside's model of a style passing through formation, crystallisation and decay (pp. 34–35), which suits our time snapshots.
- **Walser, *Running with the Devil* (1993).** Analyses metal as discourse, linking musical features to power, gender and class, and prints two Hit Parader canon lists from 1989 and 1982 (pp. 173–174). *Difference:* he reads the music for social meaning; we compare musical characteristics across bands. His canon lists are useful as a dated snapshot.
- **Pinkard, *Shoegaze* (2024).** Treats the book as "a case study of genre itself" (p. 3), letting 30 insiders define the genre in their own words. *Difference:* insider testimony rather than analysis; useful as evidence of how the genre is described.
- **Smith (2025), festival-house breakdowns.** Combines track analysis with interviews with performers. *Difference:* explains what one section type does for dancers, rather than placing tracks within a genre.

**Genre theory and song form**

- **Chart studies of song form** (von Appen and Frei-Hauenschild: US No. 1 hits 1952–1982; Summach: 700 Billboard Top 20 songs 1955–1989; Ensign: 402 Top 20 songs from 1990), summarised by von Appen (2020), pp. 91–106. They track the rise and fall of form types such as AABA, verse-chorus, prechorus and postchorus through chart samples. *Similarity:* the same chart-sampling design as our Traits going mainstream case study. *Difference:* they code form by hand on a few hundred songs; we combine hand coding of samples with audio measures, and follow a trait out of one genre into the mainstream.
- **Osborn, *Beyond Verse and Chorus* (2010) and "Subverting the Verse–Chorus Paradigm" (2013).** Defines experimental rock by its departures from verse-chorus form, especially "terminally climactic forms" that end on a new climax rather than a final chorus. *Difference:* close analysis of a hand-picked corpus of post-1990 rock; we use his conventional-experimental axis to place bands, and could test his form types with section-by-section audio data.
- **Cope, Black Sabbath and the Rise of Heavy Metal Music (2010).** Builds a core-and-periphery "syntax" of metal codes traced back to Black Sabbath, from transcription and "systematic logging" of bands across every decade (p. 4). *Difference:* it starts from one origin and follows a single line of descent; we measure distance from a centre in several directions, including towards other genres, which Kennedy says Cope's model misses.
- **Holt, *Genre in Popular Music* (2007).** Ethnography and history of genre cultures, built around center collectivities and boundaries. *Difference:* qualitative fieldwork on scenes and networks; we use his concepts but test them against measured data.

* **[Hudson, "Compound AABA Form and Style Distinction in Heavy Metal"](https://mtosmt.org/issues/mto.21.27.1/mto.21.27.1.hudson.html) (Music Theory Online, 2021).** Takes the top 20 albums of Elflein's canon (195 tracks) and charts every song's form; 87% use compound AABA or a close variant, and departures from it mark subgenres and bands. *Similarity:* a canon-based sample and a measured trait compared across positions in a genre, very close to our design. *Difference:* form is coded by hand from listening; we add audio measures and look at several traits at once.

- **Smialek, *Genre and Expression in Extreme Metal Music* (PhD, McGill, 2015).** Surveys metal genre taxonomies (family trees, maps, a popularity index), studies how fans define extreme metal against "abject" subgenres, and analyses corpora of lyrics and songs. *Similarity:* treats genre as conventions plus discourse, and links popularity to perceived inauthenticity. *Difference:* semiotic and analytical close readings of extreme metal; no measured comparison across a whole genre.
- **Swallow and Herbst, "Dissonance in Metal Music" (Metal Music Studies, 2022).** Combines analysis with musicians' and fans' explanations of why dissonance is valued. *Difference:* explains one trait's meaning; we would measure that trait's rise across subgenres and periods.

* **Weinstein, *Heavy Metal: The Music and Its Culture* (1991; rev. 2000).** The first core-and-periphery model of metal: a code that "demarcate\[s\] a core of music that is undeniably heavy metal" and a periphery of offshoots, with lite metal and thrash compared to the core (pp. 6–7). *Similarity:* the same three positions we use (core, pop edge, extreme edge). *Difference:* sociological; the code is described from culture and discourse, not measured.
* **Jordan and Herbst, "Harmonic Structures in Twenty-First-Century Metal Music" (Metal Music Studies, 2023).** A balanced corpus of 100 tracks, 20 from each of five subgenres, with chord progressions and modulations coded and compared. *Similarity:* very close to our design of comparing measured traits across positions in a genre. *Difference:* subgenres are compared with each other, not placed relative to a centre, and harmony is coded by hand.
* **Herbst, "Heaviness and the Electric Guitar" (2018).** Operationalises heaviness as sensory dissonance and tests it with acoustic measurement and a listening test. *Similarity:* a measurable version of a genre-defining quality, which we could use for the extreme edge. *Difference:* a controlled experiment on guitar sounds, not analysis of recordings.

- **McDonald, [Every Noise at Once](https://everynoise.com/) (2013–2023).** A public map of about 6,300 listener-defined genres, each placed by averaged audio features on two fixed axes (organic to mechanical, atmospheric to bouncy). *Similarity:* audio features used to position musical categories on a map, and a precedent for our big-picture view. *Difference:* it places whole genres on axes shared by all genres, with genres found from listening behaviour; we place bands relative to their own genre's centre, with genres and rosters taken from scholarship. Its "edge" means low popularity, ours means stylistic position.

## Candidate case studies

Niche, clearly defined genres are preferred over broad ones like pop. All entries are provisional.

| Genre | Centre | Pop edge | Extreme edge | Key features |
| --- | --- | --- | --- | --- |
| House | Frankie Knuckles, Larry Heard | Disclosure | Open | Four-on-the-floor kick, simple rhythms, build and breakdown structure instead of verse-chorus |
| Reggae | Open | Bob Marley | Dub (King Tubby) | Riddim, bass and drum emphasis; dub strips the song back to them |
| Doom metal | Open | Open | Sunn O))) | Open |
| Noise | Open | Open | Harsh noise wall | Open |
| Techno | Open | Open | Very minimal techno | Open |

**Shoegaze** is a priority case study. It tests first-hand knowledge against wider opinion, and it has two distinct waves: the first wave around 1988–1993 (My Bloody Valentine, Slowdive, Ride, Lush) and the revival from the 2000s to now (nu gaze, blackgaze, and the streaming-era revival). Its centre may have moved between waves, so each wave gets its own prototype. Candidate features: guitar timbre (layered, distorted, feedback-heavy, pitch-bending "glide" guitar), vocals buried in the mix, and noisiness, which can be measured.

How shoegaze has been described over time, and how those descriptions map onto musical characteristics, is tracked on its own page: Shoegaze vocabulary

My Bloody Valentine's guitar technique was unusual even within shoegaze. The genre's most famous prototype may therefore be atypical of the genre, a tension the case study examines.

**Traits going mainstream** is a second focused case study: how a genre's defining trait, such as loud-quiet dynamics or sped-up breakbeats, spread into popular music in general. See Traits going mainstream

**Genre spin-offs** looks at bands now central to a genre that formed after them, such as Talk Talk and post-rock. See Genre spin-offs

All case studies are at the brainstorming stage. Which ones are fully developed will be decided later.

## Site structure (sketch)

The finished project is a small site for students: an overview that explains the method, branching into case studies and big-picture data pages. Each page links back to the methodology and lists its sources.

1. **Overview:** what the project asks, the core concepts (centre, pop edge, extreme edge) and the methodology statement.
2. **Case studies,** one page each, built for listening along:
   - Shoegaze: roster, vocabulary timeline, first wave against revival.
   - House, dub and metal, as the books arrive.
   - Traits going mainstream: loud-quiet dynamics and breakbeats.
   - Visuals: song section plots (noisiness or loudness over time, with the timed moments marked) and, for shoegaze, a clickable phrase spiral and phrase network linking each use to its review and a timed sound example (see the Shoegaze vocabulary tab).
3. **Big picture,** built for seeing patterns across many bands:
   - Genre target: each band placed by distance from the centre, with separate directions for the pop edge and the extreme edge.
   - Books against data: each band placed once by canon score and once by audio data, with lines showing where they disagree.
   - Eras side by side: the same view repeated for each time snapshot.
4. **Sources and data:** reading list, datasets, scripts and the decision log.

## Reading list

Open access unless marked.

**House and dance music**

- Kim, Kim, Kim and Nam, ["Raveform: A Dataset of Metrical and Functional Structure Annotations for EDM Tracks in DJ Mixes"](https://transactions.ismir.net/articles/288/files/69e5eecf0612b.pdf), *TISMIR* 9(1), 2026. [Dataset](https://mir-aidj.github.io/raveform/).
- Iler, [*Formal Devices of Trance and House Music: Breakdowns, Buildups, and Anthems*](http://www.davidbardschwarz.com/pdf/Iler.final.pdf), master's thesis, University of North Texas.
- [*The Production Techniques of Two House Music Subgenres*](https://jewlscholar.mtsu.edu/bitstreams/6f564ff6-35f5-44c5-abec-36bce1f87fb5/download), thesis, Middle Tennessee State University.
- ["Breakdowns and the Aesthetic of Disorientation in Festival-House Music"](https://www.cambridge.org/core/journals/twentieth-century-music/article/breakdowns-and-the-aesthetic-of-disorientation-in-festivalhouse-music/A0748DBC5425594BE0F95D9AE0676DDC), *Twentieth-Century Music*. Paywalled.
- Mark Butler, *Unlocking the Groove*. Book.

**Metal**

- Hillier, ["Considering Genre in Metal Music"](https://digitalspace.bradfordcollege.ac.uk/10633466/wp-content/uploads/sites/568/2025/01/ConsideringGenreinMetalMusicFINAL.pdf), *Metal Music Studies* 6(1), 2020.
- Garza, ["Transcending Time (Feels)"](https://mtosmt.org/issues/mto.21.27.1/mto.21.27.1.garza.html), *Music Theory Online* 27(1), 2021.
- Coggins, ["Questions of genre in drone metal"](https://bura.brunel.ac.uk/handle/2438/19438), *Metal Music Studies* 2(3), 2016.
- Robert Walser, *Running with the Devil*. Book.

**Dub and reggae**

- Vendryes, ["Versions, Dubs and Riddims"](https://dj.dancecult.net/index.php/dancecult/article/download/678/692), *Dancecult* 7(2), 2015.
- [*Natural Audiotopias: The Construction of Sonic Space in Dub Reggae*](https://digitalcommons.usf.edu/cgi/viewcontent.cgi?article=2841&context=etd&sei-redir=1), thesis, University of South Florida.
- [*Distillation of Sound: Dub in Jamaica and the Creation of Culture*](https://digitalcommons.wayne.edu/cgi/viewcontent.cgi?article=3197&context=oa_dissertations), dissertation, Wayne State University.
- ["King Tubby meets the Upsetter at the grass roots of dub"](https://journal.equinoxpub.com/PMH/article/view/13769), *Popular Music History*. Paywalled.
- Michael Veal, *Dub: Soundscapes and Shattered Songs in Jamaican Reggae*. Book.

**Shoegaze**

- David K. Blake, ["Timbre as Differentiation in Indie Music"](https://mtosmt.org/issues/mto.12.18.2/mto.12.18.2.blake.php), *Music Theory Online* 18(2), 2012.
- Benjamin Halligan, ["Shoegaze as the Third Wave: Affective Psychedelic Noise, c. 1965–1991"](https://salford-repository.worktribe.com/OutputFile/1497897), in Goddard, Halligan and Spelman (eds), *Resonances: Noise and Contemporary Music*, Bloomsbury, 2013.
- Deruty, Meredith and Lattner, ["The evolution of inharmonicity and noisiness in contemporary popular music"](https://arxiv.org/pdf/2408.08127), *Journal of New Music Research*, 2023.
- [*My Bloody Valentine's Loveless*](https://repository.lib.fsu.edu/islandora/object/fsu%3A182579), master's thesis, Florida State University.
- [*Shoegaze: En studie av karaktäristiska drag, ideal och …*](https://www.diva-portal.org/smash/get/diva2:1672772/FULLTEXT01.pdf), Swedish student thesis on shoegaze's characteristic features and ideals.
- Ryan Pinkard, [*Shoegaze*](https://www.publishersweekly.com/9798765103418), 33⅓ Genre series, Bloomsbury, 2024. Book; covers both waves.
- Simon Reynolds, [*Still in a Dream*](https://www.hachette.co.uk/titles/simon-reynolds/still-in-a-dream/9781399618373), 2026. Book on noise pop, shoegaze and slacker rock, mid-1980s to early 1990s.
- Mike McGonigal, *Loveless*, 33⅓ series, 2007. Book.

**Theory**

- Eleanor Rosch, prototype theory.
- Lawrence Barsalou, ideal-based categories.
- The peak-shift (caricature) effect.

**Genre theory and song form**

- Fabian Holt, *Genre in Popular Music*, University of Chicago Press, 2007.
- David Brackett, *Categorizing Sound: Genre and Twentieth-Century Popular Music*, University of California Press, 2016.
- Franco Fabbri, "How Genres are Born, Change, Die: Conventions, Communities and Diachronic Processes", in Stan Hawkins (ed.), *Critical Musicological Reflections*, Ashgate, 2012, pp. 179–191.
- Nick Braae, "Categorization: Genre, Style, Idiolect, and Beyond", and Ralf von Appen, "Analyzing and Interpreting Song Forms", in Allan Moore and Paul Carr (eds), *The Bloomsbury Handbook of Rock Music Research*, Bloomsbury, 2020, pp. 225–238 and 91–106.
- Brad Osborn, *Beyond Verse and Chorus: Experimental Formal Structures in Post-Millennial Rock Music*, PhD dissertation, 2010; and "Subverting the Verse–Chorus Paradigm: Terminally Climactic Forms in Recent Rock Music", *Music Theory Spectrum* 35(1), 2013.
- Lewis F. Kennedy, *Functions of Genre in Metal and Hardcore Music*, PhD thesis, University of Hull, 2017.

**More on metal**

- Andrew L. Cope, *Black Sabbath and the Rise of Heavy Metal Music*, Farnham: Ashgate, 2010.

* Stephen S. Hudson, ["Compound AABA Form and Style Distinction in Heavy Metal"](https://mtosmt.org/issues/mto.21.27.1/mto.21.27.1.hudson.html), *Music Theory Online* 27(1), 2021. Open access.

- Eric T. Smialek, *Genre and Expression in Extreme Metal Music, ca. 1990–2015*, PhD dissertation, McGill University, 2015.
- Benjamin Hillier, "Considering Genre in Metal Music", *Metal Music Studies* 6(1), 2020, pp. 5–26.
- Reuben Swallow and Jan-Peter Herbst, "Dissonance in Metal Music: Musical and Sociocultural Reasons for Metal's Appreciation of Dissonance", *Metal Music Studies* 8(3), 2022, pp. 351–379.
- Krzysztof Skórski, "The Ever-Evolving Maze – The Analysis of Metal Genres", *Rocznik Komparatystyczny* 11, 2020, pp. 279–296. An introductory overview of metal subgenres.
- Andy R. Brown, "Heavy Genealogy: Mapping the Currents, Contraflows and Conflicts of the Emergent Field of Metal Studies, 1978–2010", *Journal for Cultural Research* 15(3), 2011, pp. 213–242. A map of metal scholarship, useful background on why musical analysis of metal came late.

* Deena Weinstein, *Heavy Metal: The Music and Its Culture*, rev. ed., Da Capo Press, 2000 (first published 1991).
* Esa Lilja, *Theory and Analysis of Classic Heavy Metal Harmony*, PhD, University of Helsinki, IAML Finland, 2009.
* Jan-Peter Herbst, "Heaviness and the Electric Guitar", *Metal Music Studies* 4(1), 2018, starting p. 95.
* Jamie Boddington Jordan and Jan-Peter Herbst, "Harmonic Structures in Twenty-First-Century Metal Music: A Harmonic Analysis of Five Major Metal Genres", *Metal Music Studies* 9(1), 2023, pp. 27–58.
* Mark Marrington, "From DJ to Djent-Step", *Metal Music Studies* 3(2), 2017, pp. 251–268. Open access via York St John's repository.
* Mark Marrington, "Paradigms of Guitar Performance Practice and the Language of Metal Music", ch. 14 in Lori Burns and Ciro Scotto (eds), [*The Routledge Handbook to Metal Music Composition: Evolution of Structure, Expression, and Production*](https://www.routledge.com/The-Routledge-Handbook-to-Metal-Music-Composition-Evolution-of-Structure-Expression-and-Production/Burns-Scotto/p/book/9781032407203), Routledge, 2025 (DOI 10.4324/9781003354451-17). Read from an OCR copy; check quotations against the published text.
* Ian Christe, *Sound of the Beast: The Complete Headbanging History of Heavy Metal*, HarperCollins, 2003. A journalist's popular history, useful for chronology and as evidence of how insiders tell the story.

**Listening data**

- Glenn McDonald, [*Every Noise at Once*](https://everynoise.com/), 2013–2023 (frozen since December 2023).
- Maura Johnston, ["How Spotify Discovers the Genres of Tomorrow"](https://artists.spotify.com/blog/how-spotify-discovers-the-genres-of-tomorrow), Spotify for Artists, 7 June 2018.
- Glenn McDonald, *You Have Not Yet Heard Your Favourite Song: How Streaming Changes Music*, 2024. Book on genre and streaming by the site's creator; not yet read for this project.

**More on house**

- Hillegonda C. Rietveld, *This Is Our House: House Music, Cultural Spaces and Technologies*, Ashgate, 1998.
- Jesse Saunders and James Cummins, *House Music: The Real Story*, 2007. A participant's memoir with contested claims.
- Stan Hawkins, "Feel the Beat Come Down: House Music as Rhetoric", in Allan Moore (ed.), *Analyzing Popular Music*, Cambridge University Press, 2003.

## Decision log

| Date | Decision | Reason |
| --- | --- | --- |
| 12 Dec 2026 | Read every roster position as "as of" its period, compare measures with the same period's genre centre, and date every visualised position | Genres move: Anthrax were extreme in the 1980s but not against today's metal |
| 12 Dec 2026 | Treat the books as the Canon and listening data as current focus; show both, labelled, in visualisations | Listening skews modern and popular; both matter, and movement between them is a finding |
| 12 Dec 2026 | Use Every Noise at Once as listener evidence, collected from hand-saved pages; do not add listener-only bands to the roster | Books decide the roster; listener data checks it and shows current focus |
| 12 Dec 2026 | Measure each band against its genre's bands of the same era (within five years, from release dates) as well as against the whole genre; add a decade-by-decade table of each genre's centre | Positions are relative to their time; the roster's period labels are subgenres for some genres, so release years define eras |
| 12 Dec 2026 | Leave out Every Noise's country- and city-based genres when collecting listener data | Important bands appear in both the country list and the genre's main list; nationally prominent bands may be under-represented |
| 12 Dec 2026 | Read genre-tag strength as a measure of leaning towards other genres, not of centrality; match tags within each source before averaging | Metal's extreme edge is tagged more strongly than its core; sources spell genres differently ("Thrash" against "thrash metal") |
| 12 Dec 2026 | AcousticBrainz export: one version per song, era from key recordings or the lower quartile of song years, tuning measures left out, bands with fewer than 10 songs left out of positions | Live versions and reissues distorted dates and averages; tuning records tape speed, not music |
| 11 Dec 2026 | Treat a genre's prototype as a community agreement (Fabbri), traced through books and reviews, not only as a cluster of audio features | Prototype theory alone does not explain how a genre's centre is agreed or changes |
| 11 Dec 2026 | Use Osborn's experimental dialectic (verse-chorus convention against experimental form) as the formal basis for the pop versus experimental axis | A tested, measurable version of the proxy for core and edge |
| 11 Dec 2026 | Read the extreme edge as an unbalanced magnification of core traits (Cope's variable coding) | Matches the black hole idea and gives it a measurable form |
| 11 Dec 2026 | Present the project as a site: overview and methodology, then case study pages and big-picture data pages | Students start with the why, then choose a route |
| 11 Dec 2026 | Estimate each band's importance with a canon score from the writing, then compare it with tag votes and audio data | Reviews exaggerate praise; disagreements between writing and data are findings |
| 11 Dec 2026 | Group each genre into time snapshots rather than its whole lifespan | A genre's characteristics change over time |
| 11 Dec 2026 | Books and articles decide which bands are canonical in each genre, and which are core or experimental; data is pulled only for those bands | Tag data proved unreliable for genre membership; fame bias accepted and acknowledged |
| 11 Dec 2026 | Audio features: AcousticBrainz for the broad picture, plus our own section-by-section analysis of a sample of a few hundred songs | Only our own analysis can measure contrast between sections |
| 11 Dec 2026 | Track both UK and US charts in the mainstreaming case study and compare them | The two markets crossed over a lot |
| 11 Dec 2026 | Start a shoegaze vocabulary page tracing how descriptions of records became the genre's vocabulary | Links critical language to measurable and audible characteristics |
| 11 Dec 2026 | Every musical characteristic gets two or three listening examples, with times in the song | Students need specific moments to hear what is described |
| 11 Dec 2026 | Measure noisiness and similar features section by section | Whole-track averages hide contrasts that define the genre |
| 11 Dec 2026 | Read reviews closely for vocabulary; collect scores as secondary data | The interest is in how the genre is described, not aggregate ratings |
| 11 Dec 2026 | Add shoegaze as a case study, with separate prototypes for the first wave and the revival | First-hand knowledge to test against wider opinion; the genre changed between waves |
| 11 Dec 2026 | Each comparable study is cited with a short statement of how its method differs from ours | Students can see where our approach fits and where it departs |
| 11 Dec 2026 | Cite all data and readings openly in each case study | Undergraduate teaching: students must be able to trace and read the sources |
| 11 Dec 2026 | Add close listening for groove, pocket and vocal inflection | These define genres but are not measurable at scale |
| 11 Dec 2026 | Drop vocal or instrumental as a measure | Too genre-specific; no meaningful spread in instrumental genres |
| 11 Dec 2026 | Normalise every measure within its genre | A value means different things in different genres |
| 11 Dec 2026 | Add the extreme ("black hole") edge alongside the pop edge | Not every edge leans towards another genre |
| 11 Dec 2026 | Favour niche, well-defined genres | Less distortion from pop crossover and fame |
| 11 Dec 2026 | Replace Wikipedia genre data with MusicBrainz, Discogs and Last.fm | Passing mentions in articles were counted as genre membership |
| 27 Nov 2026 | Model genres with Rosch's prototype theory: centre and edge artists | Starting point of the genre map |

# Shoegaze vocabulary

This page tracks how shoegaze has been described over time: which phrases began as descriptions of particular records and became the genre's vocabulary. Each phrase is mapped onto musical characteristics, with two or three songs, and moments within them, that students can listen to.

## Method

The aim is close reading of how the genre is talked about, not large-scale text mining. Review scores are still collected, but they are secondary.

1. **Collect texts in three layers:** reviews at the time of release (about 1988 to 1993), retrospective and reissue reviews of the same albums, and reviews of the revival and of first-wave bands' later albums.
2. **Pull out the descriptive phrases** and note who used them first, where and when.
3. **Trace each phrase's journey:** from describing one record, to describing a band, to describing the genre.
4. **Map each phrase to musical characteristics,** and to a measure where one exists. A phrase with no measurable partner is a finding too: it points to features that need close listening.
5. **Give every characteristic two or three listening examples,** each with a song and a time in it.
6. **Watch for canonisation:** first-wave albums were often panned when new and are now praised. Later albums by the same bands are judged against them.

Sources are chosen for consistency and informed journalism over fan opinion. A small, hand-picked sample is used rather than bulk scraping, which some sites' terms forbid.

## Phrase bank

Phrases found in the books so far, with their earliest known source. Page numbers are to Pinkard (2024), Reynolds (2026) and McGonigal (2007). Listening times marked "to confirm" still need checking by ear.

| Phrase | Origin and journey | Musical characteristic | Possible measure | Listening examples |
| --- | --- | --- | --- | --- |
| "Shoegazing" / "shoe-gazers" | Coined by Andy Ross (Sounds, Food Records) about Moose's singer at a Lush gig, 15 March 1991. First printed by Steve Lamacq in NME, 25 May 1991, about Slowdive. Moose's singer was actually reading lyrics taped to the floor (Pinkard pp. 95–97). An insult until the 2000s, then adopted with pride, partly via MySpace's genre list (pp. 141–142) | Static, inward-looking performance; looking down at effects pedals | None: about performance | Live footage |
| "The Scene That Celebrates Itself" | Steve Sutherland, Melody Maker live review of Moose, 8 June 1991; dominant for about two months (Pinkard pp. 97–98) | None: about the social scene | None | None |
| "Thames Valley", "Home Counties blues" | Short-lived press labels for the scene's southern, middle-class base; "Home Counties blues" from Guy Chadwick of the House of Love (Reynolds p. 381) | None: about place and class | None | None |
| "Wall of sound" / "walls of sound" | Phil Spector's 1960s production; producer Alan Moulder: shoegaze tried to turn Spector's "Wall of Sound" into something "more violent, more of a sonic assault" (Pinkard p. 18). Shields on the live noise section: "like putting a huge wall in between us and the crowd" (Reynolds p. 388). Now used by the musicians themselves: Rachel Goswell's one-line definition of shoegaze is "Walls of sound" (Pinkard p. 163) | Many layered, distorted guitars filling the frequency range, at high volume | Noisiness and spectral density, per section | My Bloody Valentine, "Only Shallow", 0:00–0:05 (Blake 2012); "You Made Me Realise", live noise section (Reynolds p. 388) |
| "Glide guitar" / bending chords | Shields bends whole chords with the tremolo arm in open tunings; first on "Slow" (*You Made Me Realise* EP, 1988). He says no other band did this; imitators used chorus, flanger and other pedals instead (McGonigal pp. 31–33) | Whole chords wavering in and out of tune | Pitch instability within chords; hard to measure | My Bloody Valentine, "Slow" (time to confirm) |
| "Ultra-melted" guitar | Shields: reverse reverb on full with the original guitar tone removed (McGonigal p. 50) | Smeared guitar with no clear attack | Attack softness, spectral smear | My Bloody Valentine, "To Here Knows When", "Blown a Wish" (times to confirm) |
| "Buried vocals" / "voice as another instrument" | Insiders: "vocals sunk in the mix" (Nick Chaplin, Pinkard p. 6); "using the voice more as another instrument" (Rachel Goswell, p. 11). Critic Steve Sutherland saw it as a barrier: "you can't actually be part of it" (p. 12). Reynolds: a "deliberate aesthetic choice" (p. 383) | Vocals low in the mix, words hard to make out | Vocal level relative to the band, using source separation | My Bloody Valentine, "To Here Knows When", 0:18–0:32 (Blake 2012) |
| "Ethereal", "dreamy", "otherworldly" | Insider words: "an ethereal vocal style … this misty, foggy sound" (Andy Bell, Pinkard p. 6). Shared with dream pop and the Cocteau Twins (Reynolds ch. 1, "The Ethereal World") | Reverb, delay, soft breathy singing | Reverb length, attack softness | Slowdive, "Shine": multi-tap delay and breathy vocals (Reynolds pp. 379–380); "When the Sun Hits" (times to confirm) |
| "Swoons" instead of tunes | Reynolds: "Instead of tunes, shoegaze offered swoons: sighing melodies that seemed to slip and slide" (p. 383) | Melodies that drift rather than hook | Hard to measure | To find |
| "Vague" / "vaguest music" | Brian Eno on "Soon": "the vaguest music ever to have been a hit" (Reynolds p. 382) | Blurred sound, lyrics and emotions | Hard to measure | My Bloody Valentine, "Soon" |
| "Noise and melody" / "beautiful noise" | The insiders' most common definition: "a particular concoction of noise and melody" (Sherriff), "Beautiful noise" (Guthrie), "Beauty and violence" (Moulder) (Pinkard pp. 8, 162–163) | A clear tune set against distortion | Contrast between melodic and noisy layers | To find |
| Quiet strumming cut against "blasting blare" | Reynolds on "Honey Power", which "sets the template for many songs on *Loveless*" (p. 385) | Sections contrasting sharply in loudness | Loudness and noisiness per section | My Bloody Valentine, "Honey Power" (times to confirm) |

**A ready-made vocabulary sample.** Pinkard asked his interviewees for a one-line definition of shoegaze (pp. 162–164). The answers include "Swirly, fuzzy guitars with ethereal, dreamy effects", "Hazy, thickly textured, blurred sonic immersiveness", "Walls of sound" and "It's outgrown its definition. It's just a feeling". They are a good starting set for the phrase network.

**Evidence that the vocabulary moved on to new bands.** Pinkard notes that Pitchfork's 2003 review of M83 drew "upon the same vocabulary critics used to describe the original shoegaze releases" (p. 139). That is the kind of moment the phrase spiral should capture.

**"-gaze" became a suffix.** The seventeen Every Noise pages we saved (frozen December 2023) name 29 genres containing "gaze": twelve "-gaze" compounds (nu gaze, blackgaze, doomgaze, voidgaze, bleakgaze, grungegaze, countrygaze, popgaze, psych gaze, dreamgaze, italogaze, sinogaze) and sixteen national scenes such as japanese shoegaze, shoegaze brasileiro and pinoy shoegaze. A put-down coined about one band's stage manner in 1991 now works as a word part meaning "with shoegaze textures", attached to almost any other genre. This is the end point of the vocabulary journey the phrase spiral is meant to show: from describing one band, to naming a genre, to modifying other genres. When each "-gaze" term first appeared in reviews is a question for the review sample.

## Writing to mine

| Layer | Sources | Access |
| --- | --- | --- |
| Reviews at release, about 1988 to 1993 | Melody Maker, NME, Sounds; collected in [Rock's Backpages](https://www.rocksbackpages.com/) | Paid archive; library access may cover it |
| Retrospective and reissue reviews | [Pitchfork](https://pitchfork.com/) reviews and reissue reviews; [AllMusic](https://www.allmusic.com/) | Free online |
| Revival and later albums | Pitchfork; [Metacritic](https://www.metacritic.com/) for collected critic scores | Free online |
| Insider and historical accounts | Pinkard, *Shoegaze* (2024); Reynolds, *Still in a Dream* (2026); McGonigal, *Loveless* (2007) | Books |
| Scholarship | Blake (2012) on timbre; Halligan (2013) on noise | Free online |

Test case for canonisation: Slowdive's 2017 comeback album was well received, against the usual pattern of later albums being judged worse than the early ones.

## Planned diagrams

Two detailed, clickable diagrams show how the genre's vocabulary changes over time and how it connects. Their final shape depends on how many uses of each phrase the reviews turn up, so two or three phrases are mined first, starting with "wall of sound".

- **Phrase spiral.** One spiral per phrase. It starts at the centre with the phrase's first use, for example a review of one My Bloody Valentine record, and winds outwards year by year. Each later use is a point, coloured by whether it describes one record, one band or the whole genre, so the moment it becomes genre vocabulary is visible. Clicking a point opens the review it comes from and a timed sound example of what is probably being described.
- **Phrase network.** Links phrases that appear together in the same reviews, such as "ethereal" with "buried vocals". It shows how the vocabulary hangs together, and each phrase links to its musical characteristic and listening examples.

Data each point needs: the phrase, date, publication, writer, the record or band described, the scope (record, band or genre), a link to the review, and a song with a time.

# Shoegaze roster

Shoegaze bands and how the books place them. Main sources: Pinkard, *Shoegaze* (2024), an oral history with 30 musicians, producers and journalists; Reynolds, *Still in a Dream* (2026), by a Melody Maker critic who covered the scene at the time; McGonigal, *Loveless* (2007); plus Halligan (2013) and Blake (2012). Page numbers are to these editions. Positions are the sources' views, not ours.

**Pinkard's working definition (p. 5):** a style that "first emerged in Southern England in the late '80s. Typically identified by its noisy, effects-laden guitar, obfuscated vocals, and atmospheric production", inspired "above all" by My Bloody Valentine. Its core acts: "Ride, Slowdive, Lush, Chapterhouse, Swervedriver, and Moose".

## Periods

| Period | What happened | Source |
| --- | --- | --- |
| 1988 | My Bloody Valentine's *Isn't Anything* and the *You Made Me Realise* EP set the template; a "swarm" of imitators follows | Reynolds pp. 375–6; McGonigal p. 31 |
| 1990–1992 | First wave peaks; EPs are the typical format. The scene has no settled name: "The Scene That Celebrates Itself", "Thames Valley" | Pinkard pp. 15–16; Reynolds p. 381 |
| May–June 1991 | "Shoe-gazers" first printed (NME, 25 May 1991); "The Scene That Celebrates Itself" first printed (Melody Maker, 8 June 1991) | Pinkard pp. 96–98 |
| Late 1991–1992 | *Loveless* is both "genre-defining Monument" and "tombstone"; the genre falls out of fashion around 1992 | Reynolds pp. 387, 396 |
| 1992–2002 | "Shoegaze" is a term of abuse; the bands split | Pinkard p. 135 |
| 2002–2009 | Rediscovery, mostly by young Americans: films (*Lost in Translation*, 2003), Pitchfork ranking *Loveless* No. 2 of the 1990s (2003), MySpace listing "shoegaze" as a genre bands could choose. Print use of the word rises sharply after 2002 | Pinkard pp. 136–141 |
| 2007–2017 | Reunions: My Bloody Valentine (2007; *m b v* 2013), Swervedriver (2008), Ride (2015), Slowdive (2014; album 2017), Lush (2016) | Pinkard pp. 144–152 |
| 2010s–2020s | The label spreads to a wide range of bands, including blackgaze; TikTok revival around 2023 | Pinkard pp. 140, 143 |

## Bands

**First wave (about 1988–1993)**

| Band | Position in the sources | Evidence |
| --- | --- | --- |
| My Bloody Valentine | Originator and main influence, but technically atypical | Pinkard: the main inspiration, "above all" (p. 5). Shields: "No other band played that guitar like me. No one used the tremolo arm aside from us"; the others "used choruses, pedals and flangers" (McGonigal p. 32) |
| Slowdive | Archetype: the most typical band | "The only pure shoegaze band is Slowdive. Everyone else is either a bit more rocky, or a bit more dancey, or a bit more pop" (Sherriff, Pinkard pp. 7–8); "the unadulterated essence of shoegaze" (Patman, p. 8); Shields called them "the poster child" (Mascis, p. 8). Now the biggest of the bands (p. 152) |
| Ride | Core; leaning towards rock and the charts | "Nearer to conventional rock than MBV"; Top 10 with "Leave Them All Behind" (Reynolds p. 376) |
| Lush | Core; pop potential | As much Cocteau Twins as MBV; 4AD "saw pop potential"; *Spooky* reached the Top 40 (Reynolds p. 377) |
| Chapterhouse | Core; leaning towards dance | Ride teased them for making "Pearl" "too baggy" (Melody Maker 1991, Pinkard p. 98) |
| Moose | Core; leaning towards country | *…XYZ*: "a surprising and enchanting merger of dreampop and country" (Reynolds p. 380). Source of the name "shoegazing" (Pinkard p. 95) |
| Swervedriver | Disputed: core for Pinkard, barely shoegaze for others | Core act (Pinkard p. 5); "most Americanophile" (Reynolds p. 377); "rarely actually releasing shoegaze music" (Halligan); their own Adam Franklin: "Swervedriver sounds more like Dinosaur Jr. than Lush" (Pinkard p. 7) |
| Pale Saints | Close to Slowdive | "Closest to Slowdive" (Reynolds p. 380); "Sight of You" is one of Pinkard's ten essential tracks (p. 167) |
| Drop Nineteens | American first wave | "Winona" is one of Pinkard's ten essential tracks (p. 167) |
| Catherine Wheel, Curve, Kitchens of Distinction, The Telescopes, Medicine, Swirlies | Wider circle | Named in passing (Reynolds p. 380) or in Pinkard's further listening (pp. 168–170). Halligan treats the Telescopes as experimental ("half hour bursts of white noise") |

**Revival (2000s–2020s)**, from Pinkard pp. 138–141 and his "modern shoegaze" list (pp. 170–171)

| Phase | Bands |
| --- | --- |
| Early 2000s, from electronic music | Ulrich Schnauss, M83 |
| 2000s | Jesu, Autolux, Asobi Seksu, Blonde Redhead, A Place to Bury Strangers, The Pains of Being Pure at Heart, A Sunny Day in Glasgow, The Radio Dept. |
| 2010s | DIIV, Deerhunter, Beach House, Nothing, No Joy, Ringo Deathstarr, Spirit of the Beehive; Deafheaven (*Sunbather*, 2013, popularised "blackgaze") |
| Recent | bdrmm, Whitelands, deary (Sonic Cathedral label) |
| Worldwide | Resplandor (Peru), Gnoomes (Russia), Tokyo Shoegazer (Japan), Echo Ladies (Sweden), Lucid Express (Hong Kong) |
| Reunited first-wave bands | Slowdive (*Slowdive* 2017, *everything is alive* 2023), Ride, Swervedriver, Drop Nineteens (*Hard Light* 2023), *m b v* |

**Listening list:** Pinkard's ten essential tracks (p. 167): "You Made Me Realise" and "Soon" (My Bloody Valentine), "Sight of You" (Pale Saints), "Sweetness and Light" (Lush), "Pearl" (Chapterhouse), "Vapour Trail" (Ride), "When the Sun Hits" (Slowdive), "Jack" (Moose), "Duel" (Swervedriver), "Winona" (Drop Nineteens).

## What this means for the core concepts

- **The originator is not the prototype.** My Bloody Valentine started the sound, but insiders treat Slowdive as the most typical band. Shields's own technique was unusual even within the genre: others imitated his sound with effects pedals.
- **The edges point in different directions.** Ride leans towards rock and the charts, Lush towards pop, Chapterhouse towards dance, Moose towards country, and Swervedriver towards American rock. This fits Sherriff's "more rocky, more dancey, more pop" (Pinkard pp. 7–8).
- **An extreme edge inside the core band.** Reynolds calls My Bloody Valentine's live noise section in "You Made Me Realise" (10 to 20 minutes, nicknamed "the holocaust") "perhaps … shoegaze's unsurpassable endpoint, its ultimate expression" (p. 388). This is a "black hole" case: the genre's own traits taken to their limit.
- **The genre was partly made by the press.** "A lot of it was press-created" and "I'm not even sure the music is that similar" (Emma Anderson, Pinkard p. 7). The name stuck only as the scene was ending (Reynolds p. 381) and was adopted with pride only in the revival (Pinkard pp. 141–142).
- **The genre is defined partly by what it avoids.** It "didn't really 'do' anger" (Reynolds p. 390), and its guitar was "relatively uninterested in … riffs, solos, jamming" (p. 382).
- **The sui generis artist becomes a genre.** Reynolds calls this "positive unoriginality" (pp. 375–6), which is relevant to the Genre spin-offs case study.

## The listener view: Every Noise at Once

Seventeen shoegaze-related genre pages from Every Noise at Once (frozen December 2023) were saved and processed with `everynoise_pages.py`: 2,121 artist entries, 1,659 different artists. Rank and text size on each page reflect an artist's prominence in that genre's Spotify listening. Many of the artists, especially in the newer micro-genres, are very obscure.

**Canon and current focus.** The books give the capital-C Canon; the listener data gives current focus. The two are expected to differ, because listening skews modern: there are far more relevant bands now than when the books were written, and Spotify ranks by present-day attention. Every Noise's "shoegaze" is led by Cigarettes After Sex, Mazzy Star, The Verve and Cocteau Twins, then Slowdive (5th), Alvvays, Pavement and Grouper, with My Bloody Valentine 10th. Slowdive are the highest-ranked of the books' core bands, which fits the insiders' view of them as the archetype. Ride are 32nd, Lush 25th, Chapterhouse 61st and Moose 91st. Listening also pulls famous neighbours into the genre (dream pop, Britpop, American indie and noise rock). Both views belong in the case study: the visualisation should show current listening even where it departs from the Canon, and label which is which.

| Book roster band | Every Noise genres (rank in genre) |
| --- | --- |
| Slowdive | nu gaze #1, shoegaze #5, dream pop #7 |
| My Bloody Valentine | noise pop #4, shoegaze #10, dream pop #11 |
| Lush | shoegaze #25, dream pop #37 |
| Ride | shoegaze #32, dream pop #45 |
| Pale Saints | dreamgaze #4, nu gaze #28, shoegaze #37 |
| Chapterhouse | dreamgaze #10, nu gaze #52, shoegaze #61 |
| Swervedriver | grungegaze #27, nu gaze #65, shoegaze #72 |
| Moose | shoegaze #91 |
| DIIV | nu gaze #8, modern dream pop #9, shoegaze #17 |
| Nothing | dreamgaze #2, american shoegaze #6, grungegaze #8, nu gaze #14, shoegaze #26 |
| Deafheaven | blackgaze #3 |
| M83 | not found in any of the 17 genres |

**A hub with islands.** Shoegaze and nu gaze share most of their artists (only 20% of each genre's artists appear nowhere else), with american shoegaze, indie shoegaze and dreamgaze close around them. The newer micro-genres are islands: 93–97% of the artists in popgaze, psych gaze, voidgaze, bleakgaze and sinogaze appear in none of the other sixteen pages. Overall, 84% of the artists appear in only one of the seventeen genres.

**The islands lean towards other genres.** Every Noise's "nearby" lists show where each one points: blackgaze, voidgaze and bleakgaze sit among black metal genres (atmospheric, post-, cosmic, depressive black metal); countrygaze among indie folk (Big Thief, Pinegrove, Adrianne Lenker); popgaze among garage and neo-psychedelia; psych gaze among neo-psychedelia; sinogaze is a regional scene. These are edges towards other genres in listening data, the opposite of the extreme edge.

**Listener prototypes of the modern cluster.** The artists spread across the most genres are Whirr and The Daysleepers (six each), then Nothing, Fleeting Joys and others (five). Whirr are first in american shoegaze, dreamgaze and indie shoegaze, and third in nu gaze, yet no book names them. The revival's "nu gaze" is topped by Slowdive, a first-wave band, which shows reunions being absorbed into revival listening.

**Bands prominent for listeners but absent from the books:** Cigarettes After Sex, Alvvays, Beach Fossils, Whirr, Have A Nice Life, Alcest (blackgaze), Title Fight (grungegaze) and Slow Pulp. Under the books-first rule they are not added to the roster; they are listed as listener-only candidates to check against reviews and first-hand knowledge. Whether any of them becomes canon is an open question the project can track: will Whirr ever be truly canon? Shoegaze itself shows how that happens, with first-wave albums panned at release, ranked highly by Pitchfork in 2003, and written into books from 2007 onwards.

**Map positions.** On the shoegaze map, Cigarettes After Sex and Mazzy Star sit far to the right and low (sparer and more acoustic); My Bloody Valentine and the Telescopes sit far left (denser), the Telescopes furthest; Lush sit highest (most electric). These match the books' descriptions, but the axes come from Spotify's own audio attributes and are only a rough guide.

## Precursors named

Cocteau Twins, the Jesus and Mary Chain, Sonic Youth and Dinosaur Jr (Pinkard p. 5); Spacemen 3 and Hüsker Dü, whose open tunings "would be followed by many shoegaze groups" (Reynolds p. 165); 1960s psychedelia and Phil Spector (Pinkard p. 18).

## Gaps

- The revival list comes from one book (Pinkard) and one curator (Nathaniel Cramp of Sonic Cathedral). It needs checking against reviews and genre tags.
- Pinkard's interviewees are mostly British first-wave musicians, so the first wave is seen from the inside and the revival from the outside.
- McGonigal's book is a scanned copy, so its page numbers are approximate. Halligan and Blake were read from summaries; check their quotations against the originals.

## Genre tags: MusicBrainz, Discogs and Last.fm

How strongly the three sources tag each roster band "shoegaze", averaged over the sources that cover it (0 to 1; roster\_tag\_scores.csv; see Methodology for what the score does and does not measure).

- **The first wave is unambiguous.** First-wave core, originator and edges average 0.91: Slowdive and Pale Saints 1.00, Drop Nineteens 0.97, My Bloody Valentine and Ride 0.95, down to Chapterhouse 0.73 (also tagged ambient: its dance edge). Here, unlike metal, the books' core is also the most strongly tagged.
- **The wider circle leans to neighbours.** Average 0.74: Catherine Wheel 0.76, The Boo Radleys 0.74 (also britpop), Curve 0.62 (industrial rock, alternative dance), Kitchens of Distinction 0.58.
- **The revival spreads in every direction.** Average 0.68, with the widest range: Ringo Deathstarr 1.00, Nothing 0.98 and bdrmm 0.94 are tagged as plainly as the first wave, while others lean away. To dream pop and indie pop: Beach House 0.21, The Pains of Being Pure at Heart 0.48, The Radio Dept. 0.49. To electronic music: Ulrich Schnauss 0.45 (ambient, IDM), M83 0.63 (synth-pop). To metal: Deafheaven 0.29 (black metal, blackgaze), Jesu 0.53 (post-metal, drone). The revival is the part of the genre that is leaking into other genres, which fits the "-gaze" compounds in the listener data.

## Audio positions: AcousticBrainz

2,593 songs from the 34 shoegaze roster bands (band\_positions.csv; see Methodology for what the six features can and cannot show). Magnification is how far a band goes beyond the genre's average in the direction that separates shoegaze from metal, house and reggae: in practice quieter, slower, denser and more dynamic.

- **The archetype is an ideal, not an average.** Slowdive are far from the shoegaze average (1.29) because they are magnified (+0.63; +0.75 against their 1991 peers): more shoegaze than the typical shoegaze band. The bands nearest the average are A Sunny Day in Glasgow, Spirit of the Beehive, No Joy, Drop Nineteens and Deerhunter.
- **The originator is ordinary.** My Bloody Valentine score −0.10 (+0.02 in their era): close to the genre's average, not magnified. As in Hudson's finding on Black Sabbath, the originator precedes the genre's settled form.
- **The experimental edge is magnified.** The Telescopes, the books' experimental edge, are the most magnified first-wave band (+1.00).
- **The black hole edge turns into other genres.** The most magnified bands of all are revival acts that taggers and listeners file elsewhere: Jesu (+1.17; post-metal, drone) and M83 (+1.14; synth-pop, ambient), with Ringo Deathstarr (+0.93) and Nothing (+0.89) behind them. Pushed far enough, the shoegaze direction (slower, quieter, denser) becomes ambient, drone and post-rock: the extreme edge is where the genre stops being called shoegaze. Compare the tag data, where these bands score lowest for "shoegaze".
- **The pop and rock edges sit below average.** Lush −0.50, Swervedriver −0.45, Moose −0.58 and Ride −0.29 are less shoegaze than average, in the direction of guitar rock and pop.

# House, dub and metal

What the books say about each genre's centre, edges and characteristics. Page numbers are to these editions: Butler, *Unlocking the Groove* (2006); Smith, "Breakdowns and the Aesthetic of Disorientation in Festival-House Music" (*Twentieth-Century Music*, 2025, open access); Veal, *Dub* (2007; page numbers from the 2013 ebook); Partridge, "King Tubby meets the Upsetter" (*Popular Music History*, 2007); Walser, *Running with the Devil* (1993); Elflein, *Schwermetallanalysen* (2010, in German). Positions are the sources' views, not ours.

## Metal

The two metal books agree on a centre with two opposite edges. Elflein places "Classic Metal" at the centre of a continuum, with hard rock at one end and extreme metal at the other (pp. 299–300). Walser describes two camps in the 1980s: chart-friendly "lite metal" and an underground that was "more deliberately transgressive, violent, and noisy" (pp. 13–14).

| Position | Bands | Evidence |
| --- | --- | --- |
| Founders | Led Zeppelin, Black Sabbath, Deep Purple | The sound was "definitively codified in 1970" with *Led Zeppelin II*, *Paranoid* and *Deep Purple in Rock* (Walser p. 10). Black Sabbath combine all three parts of the continuum (Elflein p. 300) |
| Centre | Judas Priest, Iron Maiden | Elflein's analyses of "Classic Metal" (pp. 135–242, 300). His canon count puts Metallica and Judas Priest as "*the* heavy metal bands" (p. 83) |
| Pop edge | Bon Jovi, Mötley Crüe, Def Leppard, Poison | Bon Jovi "fused the intensity and heaviness of metal with the romantic sincerity of pop", bringing radio play and a new audience (Walser p. 13). Fans called it "lite metal" or the music of "posers" (p. 14) |
| Hard rock edge | AC/DC, Guns N' Roses, Motörhead | They use metal's language "as ornament" (Elflein ch. 3, pp. 173–203). Rush: metal to outsiders but not to most fans (Walser p. 7) |
| Extreme edge | Metallica, Megadeth, Slayer, Anthrax (thrash, 1980s); later Sepultura, Death, Celtic Frost, Bathory, Emperor | Thrash: faster, more virtuosic, "more deliberately transgressive, violent, and noisy" (Walser p. 14). Elflein: Metallica and Megadeth have since moved towards the centre; Slayer remain extreme (p. 300). His top extreme metal bands are on p. 85 |

**Characteristics** (Elflein pp. 300–305), with possible measures:

- **Form built from a sequence of guitar riffs,** often ignoring verse-chorus structure (Hudson 2021 disputes this; see below); a separate introduction; an enlarged middle section; the breakdown (an unaccompanied riff that the drums and bass rejoin), first heard in Judas Priest. Measure: section structure, compared with verse-chorus pop.
- **Pulse-based, parallel ensemble playing:** instruments play the same rhythm together, rather than interlocking as in rhythm and blues. Rhythms are clearly duple or triple, never shuffled or swung. More interlocking moves a band towards hard rock. Measure: onset alignment between instruments.
- **Distortion dominates the guitar sound and increases from hard rock to classic to extreme metal,** with more inharmonic overtones in extreme metal, lower tunings and often scooped mid-frequencies. Measure: noisiness and inharmonicity (the measures used by Deruty et al. 2023).
- **Chromatic riffs and the tritone,** strongest in Black Sabbath and later in thrash, especially Slayer.
- **Virtuosity and control.** What separates thrash from punk is that "to be considered metal, bands must demonstrate some amount of virtuosity" (Walser p. 14).

**Change over time:** Walser's canon is a 1989 snapshot from Hit Parader magazine (Appendix 1, pp. 173–174). Elflein's is from 68 lists collected in 2006 (pp. 62–85). Comparing the two shows how the canon moved, for example the rise of thrash and extreme metal.

**Core and periphery in metal theory** (Cope, *Black Sabbath and the Rise of Heavy Metal Music*, 2010; Kennedy 2017, pp. 122–125):

- **Core codes, traced to Black Sabbath.** Cope uses "the core and periphery model, identifying and situating 'key' codes that appear to be present in all forms of metal (the core) and the peripheral codes that become important in the formation of sub-genres", such as synthesisers in black and symphonic metal (p. 4). His core devices: "modal lines, down-tuned guitars, angular riffs, sequences of power-chords, high-speed drumming techniques, rabid vocals" (p. 134), with the tritone and flat second as recurring signatures (p. 139). He built the model from extensive listening, transcription (especially of guitar parts) and "systematic logging of the results" across bands from every decade (p. 4).
- **Metal and hard rock as two lineages.** Black Sabbath made "radical and extensive transgressions" of their blues and rock and roll origins, while Led Zeppelin's "more moderate transgressions" kept blues stylings (pp. 1–2). So Cope places Led Zeppelin at the start of hard rock, not metal, against Walser and Weinstein (p. 4). His hard rock lineage includes AC/DC, Aerosmith, Guns N' Roses, Mötley Crüe and Queen, with named tracks such as "Back in Black" and "Welcome to the Jungle" (p. 134).
- **Magnification, again and again.** The New Wave of British Heavy Metal was "magnifying the angry performative styles and devices initiated by Black Sabbath" (p. 120); thrash bands such as Slayer combine down-tuned riffs and rabid vocals with frenetic tempos, "thus magnifying the aggression of earlier developments" (p. 104); Cradle of Filth "magnified the drama" of metal's multi-section structures (p. 127); later bands magnified Black Sabbath's lyrical themes (p. 90). The 1980s were "a crystallising of the heavy metal genre" (p. 120).
- **Variable coding, and a mainstream centre.** "Machine Head, arguably, represent the mainstream in metal because their sound is one that balances an even mix of the core syntactical devices" (pp. 133–134). Subgenres arise by "the emphasising and privileging of some devices or events over others": all the core devices are present, but bands "emphasise certain of those devices and play down others"; at other times new sounds are imported from the periphery, "but the dominant sound remains that of metal due to the dominant presence of the key, core codes" (p. 134).
- **Why this matters here.** Variable coding is a direct model for the extreme edge: an unbalanced magnification of core traits, not a move towards another genre. Imports from the periphery (keyboards, electronica, orchestras) are the edges that lean towards other genres. And a band at the centre is defined by balance, not by being the most typical on any single trait.
- **Listening examples from Cope:** the centre, Machine Head, "Imperium" (2003) and "Death Church" (1994); the origin, Black Sabbath, "Black Sabbath" and "War Pigs" (1970); Venom, "Black Metal" (1982); Iron Maiden, "Aces High" (1984); Metallica, "Master of Puppets" (1986); Slayer, "Sex, Murder, Art" (1994); Napalm Death, "Deceiver" (1987) (pp. 127–139).
- **Kennedy's critique.** The model ignores influences from outside metal, such as punk on Motörhead and grindcore on the blast beat, so it cannot see edges that lean towards other genres (Kennedy pp. 124–125).

**Song form at the centre and the edges** ([Hudson, "Compound AABA Form and Style Distinction in Heavy Metal", *Music Theory Online* 27(1), 2021](https://mtosmt.org/issues/mto.21.27.1/mto.21.27.1.hudson.html); open access; references are to paragraph numbers):

- **Method.** Hudson charts the form of all 195 tracks on the top 20 albums of Elflein's canon (¶1.3): a canon-based sample, as in our plan.
- **The centre uses a song form.** 116 tracks (59.5%) are a perfect "compound AABA" (verse-chorus units, a bridge, then a return), and 170 (87.2%) are close variants (¶¶3.0–3.1). "Compound AABA remains the normative form in metal music" (¶6.0). This contradicts Elflein and Cope, who play the form down (¶1.2): metal's mainstream sits inside the verse-chorus paradigm, and its edges are marked by departures from it.
- **Departures mark positions.** Megadeth "doesn't have a single song that can be read as a perfect compound AABA form" (¶5.2.1). Black metal uses stasis: Mayhem's "Freezing Moon" repeats one riff from 3:59 to 5:50 (¶¶5.5.2–5.5.3). Meshuggah's songs often lack identifiable verses or choruses (¶5.7.4). Progressive metal stretches the form: Queensrÿche's "Suite Sister Mary" runs over ten minutes (¶5.7.0). Melodic death metal returns to verse-chorus form (¶5.6.2).
- **The hard rock edge.** Motörhead's *Ace of Spades* has the most perfect forms of any album, but its A sections are often verse-only, recalling earlier rock (¶¶5.3.0–5.3.1). AC/DC and Guns N' Roses use more vamps and extended choruses; AC/DC brings back a full verse after the bridge in only 5 of 20 songs (¶¶5.4.2–5.4.3).
- **The origin is not the norm.** Black Sabbath's *Paranoid* has fewer perfect forms than most albums: "Black Sabbath's early albums precede the genre's coalescence around compound AABA as a default form" (¶5.2.4). This is the same pattern as My Bloody Valentine in shoegaze.
- **Form as positioning.** Small differences in how bands realise the form work as social and aesthetic positioning, tied to imagined communities of fans (¶¶4.6–4.12).
- **Timed listening examples:** Metallica, "Master of Puppets", second A section 2:09–3:33, and "Blackened", bridge 2:36–5:50; AC/DC, "Back in Black", B section 1:49–2:30 and bridge 2:50–3:10; Pantera, "This Love", bridge 3:10–3:44 (¶¶2.3–2.7).

**Extreme metal, the mainstream and intensification** (Smialek, *Genre and Expression in Extreme Metal Music, ca. 1990–2015*, PhD, McGill, 2015; Swallow and Herbst, "Dissonance in Metal Music", *Metal Music Studies*, 2022; Hillier, "Considering Genre in Metal Music", *Metal Music Studies*, 2020; Skórski, "The Ever-Evolving Maze", *Rocznik Komparatystyczny*, 2020):

- **A core with contested edges.** Hillier: metal "operates in a core-and-periphery model; there are certain bands or albums that are indisputable and form the core of the genre while the outer boundaries and contentious examples are heavily contested" (p. 6). He maps subgenres as a "genre web" rather than a family tree, and proposes five characteristics for defining them: pitch, timbre, form, rhythm and aesthetics (pp. 5–6).
- **Intensification is built into the genre.** Swallow and Herbst quote Berger and Fales: metal fans hear a quality, "heaviness", that defines the genre, "a genre that must demonstrate greater X – that must increase in Xness – over time". Dissonance has increased in the extreme subgenres (death, black, deathcore, grindcore) but not in "lite metal" (p. 352). In mainstream pop, dissonant features are "fleeting points of tension"; in extreme metal it is a central aesthetic feature (p. 351). This is the extreme ("black hole") edge as a historical process, and dissonance is measurable in the full AcousticBrainz data.
- **Extreme metal defines itself against the pop edge.** "Trend" is entirely negative in the extreme metal scene; fans define themselves against popularity and an exaggerated idea of a single "mainstream" (Smialek pp. 67–68). The "abject" subgenres (glam metal, nu metal, metalcore) are criticised for appropriating "the transgressive sounds of metal (guitar distortion, power chords, rough vocals)" while discarding its less accessible traits, in "a radio-friendly, four-minute format in verse-chorus form" (p. 92). Skórski calls thrash "an utter reversal of mainstream-focused glam metal" (p. 287).
- **A pop turn inside extreme metal.** Melodic death metal emerged in the mid-1990s when older death metal bands such as Deicide and Obituary were selling a third of their earlier album sales. It was "based on salient lead-guitar melodies, clear production quality, consonant lead-guitar harmonies, and verse-chorus form" (Smialek pp. 196–197). Carcass's *Heartwork* (1993), recorded while the band negotiated a major-label deal, is named as a progenitor; then Gothenburg bands such as At the Gates and In Flames (p. 196).
- **A trait magnified into a subgenre.** The breakdown began as an occasional, especially heavy slow section in thrash and death metal and became "an almost defining marker of deathcore" (pp. 92–93). Examples of the early form: Slayer, "Raining Blood" (1986), 2:54–3:21, and "War Ensemble" (1990), 3:25–3:45 (p. 93 n. 57).
- **The originator is not the prototype, again.** Venom are usually named as black metal's point of origin, but "their sound only vaguely resembles most current black metal bands"; early "black metal" meant anything Satanic (Smialek p. 30). Genre labels change meaning over time as discourse changes, not only as the music changes (p. 31).

**Metal's code, harmony and heaviness** (Weinstein, *Heavy Metal: The Music and Its Culture*, rev. ed. 2000; Lilja 2009; Herbst 2018; Jordan and Herbst 2023; Marrington 2017 and "Paradigms of Guitar Performance Practice"):

- **The original core-and-periphery statement.** Weinstein: metal's code "is not systematic, but it is sufficiently coherent to demarcate a core of music that is undeniably heavy metal. It also marks off a periphery at which heavy metal blends with other genres of rock music or develops offshoots of itself that violate parts of its code or develop new codes." The two main offshoots, "thrash metal and lite metal", are treated "in terms of their similarities to and differences from the core" (pp. 6–7). This is our pop edge and extreme edge, first set out in 1991. Kiss and Aerosmith were "too melodic" to count as metal in the 1970s; lite metal later "embraced Aerosmith's melodic vocal style", which let them into the broadened genre.
- **Heaviness can be measured.** Herbst models heaviness as sensory dissonance: in an acoustic experiment and a listening test, both more distortion and more complex chords reduce sensory consonance, especially together; metal fans are only marginally bothered by sensory dissonance (*Metal Music Studies* 4(1), 2018, p. 95). Lilja finds that distortion makes the guitar's sound more harmonic and favours chords built from a root's lowest partials, such as power chords, which is why classic metal handles the minor triad and other chords differently from other styles (2009, Conclusions, pp. 211–212).
- **Harmony separates subgenres.** Jordan and Herbst (Metal Music Studies 9(1), 2023, pp. 27–58) analysed 100 tracks released since 2000, 20 each from power metal, black metal, metalcore, melodic death metal and progressive metal. All draw on 1970s–80s heavy metal harmony, but power metal and black metal are the most distinct: black metal favours non-diatonic minor chords "for a dark atmosphere and dissonant aesthetic"; power metal favours the brighter Dorian mode with classical secondary dominants and diminished sevenths.
- **Edges towards electronic music keep the core.** Nu metal, industrial metal and djent, which absorbed sampling, programming and DAW production, have all been "contested in regard to their legitimacy as 'metal'", but "metal's riff-based core has in each case remained largely intact", which keeps them in metal's lineage (Marrington, "From DJ to Djent-Step", *Metal Music Studies* 3(2), 2017). A clear case of an edge that leans towards another genre while keeping the core code.
- **Timed listening examples for classic metal guitar** (Marrington, "Paradigms of Guitar Performance Practice and the Language of Metal Music"): Judas Priest, "Beyond the Realms of Death", Tipton's solo 3:10–4:40; "Hell Bent for Leather", two-handed tapping solo at 1:36, back to an aeolian blues palette at 1:46; "Let Us Prey/Call for the Priest", four-part guitar harmony 3:08–3:39 and harmonised guitars 4:47–5:10; Iron Maiden, "The Trooper", solos by Smith 2:12–2:35 and Murray 2:36–2:59.

**The listener view of metal** (Every Noise at Once, frozen December 2023; 53 metal genre pages, including plain "metal", glam metal, NWOBHM, groove, melodic death metal and grindcore, plus six rock pages for the crossover: rock, classic rock, hard rock, blues rock, progressive rock and psychedelic rock; micro-genre artists are often obscure). Every metal band on the book roster now appears on at least one page.

- **Where Canon and current focus agree: thrash.** Unlike shoegaze and house, the canonical bands top their listener genre. Thrash metal is Metallica #1, Megadeth #2, Slayer #3, Sepultura #4, with Anthrax #8. Speed metal is Megadeth, Slayer, Motörhead.
- **Positions are relative to their time.** The books' extreme edge of the 1980s now lies near the centre of listening. Slayer are #1 on the death metal page, which listeners fill mostly with thrash (Slayer, Sepultura, Arch Enemy) before Cannibal Corpse (#4) and Death (#5). Anthrax also appear in rap metal (#22) and nu metal (#84), a trace of their crossover with Public Enemy.
- **Black metal's listener prototype is its most accessible edge.** The black metal page is led by Dimmu Borgir and Cradle of Filth, the symphonic, commercially successful bands the books place at the commercial end of the extreme edge, with Mayhem #4, Bathory #6 and Venom #15. Again the originator (Venom) is not the prototype.
- **A counter-example: djent.** Meshuggah, the originators, are #1 on the djent page, so the pattern is not universal.
- **The pop edge has become the biggest hub.** Nu metal shares almost everything (only 6% of its artists appear nowhere else) with alternative, rap and funk metal: Linkin Park, System of a Down, Deftones, Slipknot, Korn. Alternative metal's top ten includes blink-182, Foo Fighters and Nickelback. Smialek's "abject" subgenres (glam, nu metal, metalcore) dominate current listening. A second hub joins metalcore, melodic metalcore, progressive metalcore and djent (Bring Me The Horizon, Killswitch Engage, Parkway Drive, Architects); a third joins power, symphonic, melodic and neo-classical metal (Nightwish, Sabaton, Helloween, Rhapsody).
- **The book roster in listener data.** Machine Head, Cope's balanced mainstream, rank #8 in industrial metal. Pantera rank #19 in nu metal. In Flames, the Gothenburg pop turn, rank #5 in melodic metalcore. Pantera rank #2 in groove metal, behind Five Finger Death Punch. Black Sabbath are #1 in Birmingham metal and #3 in metal, but not in proto-metal, which Every Noise fills with Hendrix, Steppenwolf and Mountain. Unearth rank low (metalcore #119).
- **Islands and leans.** 80% of the artists appear in only one of the 42 genres. The islands are black metal's sub-scenes (dark, instrumental, industrial and Christian "unblack" metal, 86–99% unique), the French neo metal scene (99%), the new wave of glam metal (100%) and proto-metal (95%). Leans run towards other genres as Cope's periphery predicts: ambient black metal towards "voidgaze" (a shoegaze link), post-metal towards drone and sludge, industrial metal towards EBM, funk metal towards funk rock, jazz metal towards jazz fusion.
- **The listener centre of metal is the 1980s extreme edge plus the classic core.** The plain "metal" page is led by Metallica, Ghost, Black Sabbath, Iron Maiden, Mötley Crüe, Ozzy Osbourne, Megadeth, Pantera, Slayer and Judas Priest. Metallica are #1 in metal, hard rock, thrash and old school thrash: the band Walser placed at the extreme edge in 1989 is now the listeners' centre of metal and of hard rock. Elflein noted this movement in 2010 (p. 300). Ghost, at #2, are a recent band at the listener centre, a case for watching whether current focus becomes Canon.
- **Hard rock is the bridge between metal and rock.** Metal shares 57 artists with hard rock but only 8 with classic rock; hard rock shares 93 with classic rock and 95 with glam metal; classic rock shares none with thrash metal. This is Elflein's continuum (hard rock – classic metal – extreme metal) in listener form. The hard rock page is Metallica, AC/DC, Guns N' Roses, Led Zeppelin, then Korn at #5: nu metal now sits inside hard rock.
- **Cope's two lineages show up.** Led Zeppelin are not on the metal page at all (hard rock #4, classic rock #8), while Black Sabbath are #3 in metal. This supports Cope's view that Zeppelin start hard rock and Sabbath start metal (pp. 1–4), against Walser's three founders. Deep Purple sit between them (metal #11, hard rock #46).
- **The pop edge has merged with arena rock.** The glam metal page is Guns N' Roses, Bon Jovi, Mötley Crüe, Ozzy Osbourne, Foreigner, Def Leppard, Heart, Survivor, then Judas Priest at #9, with Boston, REO Speedwagon and Europe close behind. Weinstein's "lite metal" is filed by listeners alongside AOR, nearer rock than metal.
- **Rush are progressive rock to listeners.** Rush are #6 in progressive rock and only #49 in hard rock, which matches Walser's point that they were metal to outsiders but not to most fans (p. 7).
- **NWOBHM: the scene contains the pop edge.** Iron Maiden are #1, Def Leppard #2 and Venom #4. One scene produced the centre, the pop edge and the originator of black metal.
- **Originators as prototypes, sometimes.** Napalm Death are #2 in grindcore and Carcass #1 in deathgrind. But melodic death metal is led by In Flames, Amon Amarth and Arch Enemy, with the books' progenitors lower: Dark Tranquillity #10, Carcass #11, At the Gates #17.
- **Edges towards punk.** Grindcore's nearby genres include powerviolence and crust punk, and NWOBHM's include several punk and hardcore scenes. This is the outside influence Kennedy says Cope's model cannot see (pp. 124–125).
- **A genre named after a place.** Birmingham metal (Black Sabbath, Ozzy Osbourne, Judas Priest, Napalm Death, Godflesh) holds the founders, the centre and the extreme edge in one city.
- **Progressive metal leans three ways.** The progressive metal page is led by Tool, Dream Theater, Opeth, Angra, Porcupine Tree and Trans-Siberian Orchestra, with Queensrÿche #7. It shares the most artists with progressive rock (37: Porcupine Tree, Steven Wilson, Anathema, Katatonia), then power metal (23: Angra, Stratovarius, Sonata Arctica, Kamelot), then djent (13: Periphery #9, TesseracT, Animals As Leaders). So the genre is a meeting point of edges, not one line from the centre. Fates Warning, usually named with Queensrÿche and Dream Theater as an early progressive metal band, rank only #69: the originator-is-not-prototype pattern again. Meshuggah are filed under djent, not here, and Rush only under progressive rock.
- **Two names, two generations.** Every Noise has a separate, smaller "prog metal" page led by recent bands (Sleep Token, Leprous, Riverside, Voyager, Pain of Salvation). It shares only 8 artists with "progressive metal", and its neighbours include emo, "dreamo" and "progressive alternative". The short name marks a newer scene and its audience: Canon and current focus split across two labels for what sounds like the same genre.
- **Mirror genres are not informative for metal.** Almost every metal page's "mirror" (most distant) genres are children's music from around the world. That is a fair picture of metal's opposite, but it says nothing about what each subgenre defines itself against, so mirror lists are not used in the analysis.

**Genre tags for the metal roster** (MusicBrainz, Discogs and Last.fm, averaged; roster\_tag\_scores.csv; see Methodology on what the score measures):

- **A gradient from extreme to hard rock.** Extreme edge 0.96 (Morbid Angel, Emperor, Mayhem 1.00; Slayer 0.99), core 0.86 (Iron Maiden 0.99, Judas Priest 0.98), the melodic death metal turn 0.89, pop edge 0.67, founders 0.41, hard rock edge 0.25 (AC/DC 0.18, Aerosmith 0.07, Rush 0.05).
- **The founders split as Cope says.** Black Sabbath 0.94; Deep Purple 0.21; Led Zeppelin 0.09. The tag sources, like Every Noise's listeners, put Zeppelin in hard rock.
- **Two pop edges, two outcomes.** The 1980s pop edge is now labelled mostly hard rock: Bon Jovi 0.31, Def Leppard 0.33, Poison 0.61, Mötley Crüe 0.71. The later "abject" bands stay firmly metal: Korn 0.97, Unearth 0.93, Papa Roach 0.82. Whatever the extreme scene thinks of nu metal and metalcore, the databases file them as metal.
- **Where the books and the tags disagree.** Scorpions are core in the books but score 0.43 (tagged mostly hard rock). Motörhead are the books' hard rock edge but score 0.87 (tagged heavy metal).

**Audio positions for the metal roster** (AcousticBrainz, 8,943 songs from 50 bands; band\_positions.csv and genre\_eras.csv; see Methodology for what the features can and cannot show). Magnification is how far a band goes beyond the genre's average in the direction that separates metal from the other genres studied.

- **The books' positions appear in the audio.** Mean magnification by roster position: founders −1.38, hard rock edge −0.51, core −0.42, pop edge −0.16, extreme edge +0.47, the melodic death metal turn +0.61. The most magnified bands are black metal and grindcore: Emperor +1.85, Gorgoroth +1.49, Immortal +1.42, Napalm Death +1.31, Dimmu Borgir +1.13. Cope's extreme edge as "magnification" of core traits is visible in whole-track features.
- **Metal increases in Xness, then a pop edge pulls back.** The centre of each decade's bands, along metal's own direction: 1970s −1.06, 1980s −0.14, 1990s +0.48; the three 2000s bands (Papa Roach, System of a Down, Unearth) fall back to −0.07. This is the "increase in Xness" of Berger and Fales across the canon's decades.
- **Positions relative to their time.** Judas Priest score −0.42 against metal as a whole but +0.29 against their 1970s peers: at the heavy end in their day, mid-table now. Korn are −0.39 overall but −0.80 against their late-1990s peers, when black metal set the pace: the pop edge is clearer in its own era. Emperor (+1.85 → +1.47) and Mayhem (+0.83 → +0.39) are less extreme against 1990s peers than against the whole genre.
- **Where the audio does not follow the books.** Thrash does not stand out from its 1980s peers in these features: Slayer +0.08 overall and −0.06 in era, Megadeth +0.02, Metallica −0.42. Thrash's extremity lies in speed of riffing, distortion and dissonance, which whole-track loudness, tempo and timbre summaries do not capture well; the full low-level data is needed to test it. Motörhead, the books' hard rock edge, score +0.60, closer to the extreme edge, as their tags (0.87 metal) also suggest.
- **Average and ideal.** The bands nearest metal's average are Sepultura, Def Leppard, Venom, Scorpions and Accept; Machine Head, Cope's balanced centre, are close (0.64) but not closest. Led Zeppelin (2.97) and Emperor (2.06) are furthest, in opposite directions.

## House

Butler traces house to disco DJs in gay, mainly African American clubs: Frankie Knuckles at the Warehouse in Chicago remixed disco with new bass lines and drum-machine parts, and the style took its name from the club (pp. 39–40). The first house records came out in 1983–84: Jesse Saunders, "On and On", and Jamie Principle, "Your Love" (p. 40).

| Position | What it is | Evidence |
| --- | --- | --- |
| Origins | Chicago house: Frankie Knuckles, Jesse Saunders, Jamie Principle; Roland TR-808, TR-909 and TB-303 machines | Butler pp. 39–40 |
| Song edge (towards pop) | "Vocal" house: gospel-style vocals, swing-quantised rhythms, "songs" | Butler pp. 40–41 |
| Stripped edge | "Tracks": instrumental, "stark and minimal", built from drum-machine rhythms, described as "tracky" | Butler p. 41 |
| Acid house | Track-based Chicago house built on the distorted TB-303 bass line; in the UK "acid house" became a catch-all name for house | Butler p. 45 n. 36 |
| Festival house (2010s) | House as heard at big EDM festivals; built around breakdowns that drop the drums and disorient dancers before a climax | Smith (2025) |

The song/track split runs through the whole genre and dates back to the mid-1980s (Butler p. 41). It gives house its own pull in two directions: towards pop songs and towards stripped-down rhythm.

**Characteristics,** with possible measures: drum-machine four-on-the-floor beat and bass line; the song/track balance (measure: presence and level of vocals, melodic content); breakdowns that remove the drums (Smith; measure: section-by-section onset density); disco and gospel roots in vocal house.

**More from the house sources** (Rietveld 1998; Saunders and Cummins 2007; Hawkins 2003)

- **A working definition, with a warning.** House has "the format of a repetitive 4/4 beat, roughly between 120 and 140 bpm", is shaped by its production technologies, and is "a functional type of dance music produced specifically for the use by DJs". But "there is not one 'real and true' form of house music" (Rietveld p. 4). Its roots in African American and Latino Chicago and New York shaped its gospel-style vocals and its gay disco context (p. 6).
- **Acid house as an extreme edge.** Phuture's "Acid Trax" (Trax, 1987), "a pulsing dance track with a chaotic bass line", gained international success, and "acid house" put house on the map in Britain in 1988 (Rietveld p. 4). Butler calls it track-based Chicago house built on the TB-303 (p. 45 n. 36).
- **A contested origin story.** Saunders separates "Warehouse music", Frankie Knuckles's style of DJing disco, from "House music", which he claims as "a separate genre of music from Disco crafted from my own two hands" (pp. 11–13). He gives his own definition: "Musically, House music is the four on the floor—a relentless beat" (p. 10). Butler places Knuckles at the origin instead (pp. 39–40). The disagreement is a teaching example: insiders' accounts compete, as they do in shoegaze.
- **A timed listening example.** Hawkins analyses Lil' Louis, "French Kiss" (1989), section by section (Table 5.1): a four-on-the-floor kick drum and syncopated organ riff, then a break section where the groove slows almost to a stop and vocal moans take over, before the beat returns. It was a commercial hit, so it also shows house at its pop edge. Other examples named: Fingers Inc, "Can You Feel It" (1988), with Chuck Roberts's "This is our house" speech (Rietveld p. 4).

**The listener view of house** (Every Noise at Once, frozen December 2023; 34 house genre pages, 4,323 artist entries, 3,694 artists; many micro-genre artists are very obscure):

- **Two hubs: Canon and current focus.** The plain "house" genre is current focus: Calvin Harris, Tiësto, Fred again.., Jax Jones, Purple Disco Machine, Disclosure (6th), FISHER. The Canon survives in heritage genres that share their artists closely: chicago house (only 17% of its artists appear nowhere else), classic house, acid house and deep house. Artists spread across the heritage hub include Frankie Knuckles, Larry Heard, Robert Owens, DJ Sneak and Louie Vega; across the modern hub, CID, Tchami, Oliver Heldens and Chris Lake. Listening keeps the Canon alive by giving it a "classic" label of its own.
- **The book roster in listener data.** Marshall Jefferson ranks highest: acid house #2, chicago house #3, classic house #4. Frankie Knuckles: acid house #9, chicago house #9. Larry Heard as Mr. Fingers: acid house #12, chicago house #19. Lil Louis: chicago house #36. Phuture: acid house #30. Jesse Saunders, who claims the first house record, ranks low (chicago house #66). Peech Boys do not appear.
- **The originator of an extreme edge is not its listener prototype.** Acid house is led by Guru Josh Project, Marshall Jefferson, Felix Da Housecat and The KLF, with 808 State and The Shamen close behind: largely the British rave crossover, not Phuture's "Acid Trax" (30th). This repeats the shoegaze pattern, where famous neighbours top the listener genre.
- **Islands that lean outwards.** 87% of the artists appear in only one of the 34 genres. Acid house points towards techno and Detroit techno; hard house towards hardcore breaks and trance; outsider house towards dub techno and microhouse; pop house towards national dance-pop scenes.
- **Some genres are uses, not styles.** Chill house, lounge house and vapor house share no artists with any other house genre, and chill house's "nearby" list is simply alphabetical, a sign it has no real neighbours. These look like playlist or mood categories rather than musical genres. That is worth discussing with students alongside Rietveld's point that house is "a functional type of dance music" (p. 4).

**Genre tags for the house roster:** the Chicago core scores 0.89–1.00 for house labels; Phuture 0.79 ("acid house" and "acid"); the garage precursors lean to disco and funk (Larry Levan 0.66, Peech Boys 0.25). None of the house roster is among the 20,000 artists the Last.fm collection covered, so these scores rest on MusicBrainz and Discogs only: another sign that the Canon is not current focus.

**House's song edge and its roots in listener data** (Every Noise: disco, disco house, diva house, piano house, uk garage and vocal house; garage house was already saved):

- **Listening does not show descent.** Butler's origin story runs from disco through Knuckles's remixes to house, but the disco page (Bee Gees, Earth, Wind & Fire, Nile Rodgers, Diana Ross, Donna Summer) shares only 3 artists with any house page; its neighbours are funk, soul and Motown. Every Noise measures what is listened to together now, not where a genre came from, so lineages have to come from the books.
- **The listeners' "vocal house" is not Butler's.** Butler's vocal house is Chicago records with gospel-style singing. Listeners' vocal house and disco house are near-identical (39 shared artists) and made of late-1990s and 2000s club and chart hits: Bob Sinclar, Martin Solveig, Armand Van Helden, Modjo, Roger Sanchez. Diva house is the early-1990s chart edge (La Bouche, Corona, SNAP!, Crystal Waters, Robin S, CeCe Peniston), with eurodance among its neighbours: the pop edge leaning towards Eurodance. Frankie Knuckles appears only at diva house #33.
- **New York's line survives as garage house.** Todd Terry, Masters At Work, Kerri Chandler, Blaze, Barbara Tucker and Adeva, 81% unique to that page; Larry Levan, whose Paradise Garage gave the style its name, is only #103.
- **Piano house is the British rave island again.** Alison Limerick, N Joi, Awesome 3, Happy Clappers; 94% unique, with italo house, uk house and acid house nearby, the same rave cluster that leads acid house.
- **UK garage has left house.** The Streets, Katy B, MJ Cole, Artful Dodger and Ms. Dynamite; its neighbours are speed garage, 2-step and UK funky, and it shares only 2 artists with garage house despite the name. Todd Edwards, in both, is the bridge. This is a genre spin-off in the sense of the Genre spin-offs case study: a borrowed name, then a separate scene.

**Where house meets techno and rave** (Every Noise: techno, detroit techno, proto-techno, ambient techno, hard techno, hardcore techno, rave, techno rave; dub techno was already saved):

- **Acid house is the bridge to techno.** The techno page shares 21 artists with acid house, against 9 with deep house and 7 with chicago house; detroit techno shares 10 with acid house. This confirms with shared artists what the nearby lists suggested: acid house is the edge of house that leans towards techno.
- **Detroit's originator is not its prototype.** Of the Belleville Three, Kevin Saunderson, the most commercially successful (Inner City), is detroit techno #2 and techno #5; Derrick May #10; Juan Atkins, usually named as the originator, #22. Moodymann is #1 and Richie Hawtin #3.
- **"Proto-" pages keep lineage.** Unlike disco and house, the techno lineage is visible: proto-techno is Kraftwerk #1, then Yellow Magic Orchestra and Yello, with Atkins's Cybotron #9 and Model 500 #12. A "proto-" label is a historical category made by the site, so lineage appears in listener data only where someone has named it.
- **The originators of dub techno rank below its followers.** Basic Channel are dub techno #21 and Moritz Von Oswald #13, behind Andy Stott and Shed.
- **Rave and hardcore: one edge, two directions.** Rave is the British crossover again (The Prodigy, The Chemical Brothers, Orbital, 808 State, Altern 8), sharing most with hardcore techno. Hardcore techno holds both gabber (Angerfist, Paul Elstak), the extreme edge magnified in tempo and distortion, and happy hardcore (N-Trance, Dune, Charly Lownoise & Mental Theo), which takes the same speed towards pop. Magnifying a trait and leaning towards pop can happen together.
- **Same word, two generations.** "Rave" (1990s) and "techno rave" (2020s: OGUZ, Nico Moreno, Kozlov) share no artists. Hard techno and techno rave are 97% islands of new artists, near schranz, hard industrial techno and psytrance: today's extreme edge of club music, with no overlap with the Canon.

**Audio positions for the house roster** (AcousticBrainz; seven bands with at least 10 songs): Frankie Knuckles is nearest the genre's average (0.45), so in house the books' origin is also the audio centre. Phuture are the most magnified house act (+1.39, and +1.30 against their 1980s peers): acid house as the extreme edge, as Rietveld and Butler describe it. Jesse Saunders, Peech Boys and Larry Levan have too few songs in the data to place.

## Dub

Both sources describe dub as a process rather than a set of songs. Partridge: dub is "a process of deconstruction, by which the engineer strips music down to its basic rhythm components, introduces novel elements, and thereby provides a new interpretation" (abstract, p. 309).

| Position | Who | Evidence |
| --- | --- | --- |
| Centre: the engineers | King Tubby, Lee Perry; also Errol Thompson, Sylvan Morris, Scientist, Prince Jammy, Philip Smart | Veal chs. 3–6; Partridge. King Tubby was "the master practitioner" of dropping parts out (Veal p. 120) |
| Song-based reggae (towards pop) | Bob Marley and the Wailers | Marley's international success came through artist-based marketing to Western audiences (Veal p. 6). A Jamaican source recalls that local audiences "weren't really listening to Bob … They were more listening to rootsier sounds", and that Marley's rhythm tracks "were not like what was currently taking place in Jamaica" (p. 5). Marley wrote "passionate political and religious songs"; the engineers turned songs into source material (p. 217) |
| Later forms | Deejaying over dub ("rub-a-dub") led to dancehall; dub poetry (Linton Kwesi Johnson, Mutabaruka) | Veal p. 62 |
| Influence | Early hip-hop, punk and British underground music; remix culture in electronic music | Veal pp. 3, coda |

**Characteristics,** with listening examples and possible measures:

- **Dropping out vocal and instrumental parts,** first to fix mistakes, then as "one of the fundamental compositional strategies in dub" (Veal p. 52). Example: King Tubby's "Three Blind Mice" mix, drums drop out at about 1:40 (p. 88). Measure: the number of active parts over time.
- **Drum and bass foregrounded.** Example: Chinna Smith, "Satan Side", remixed by Karl Pitterson as "Black Heart", a bare drum and bass mix (p. 59). Measure: low-frequency share of energy.
- **Vocal fragments** that appear and disappear. Example: "Say So", from *King Tubbys Meets Rockers Uptown* (p. 65).
- **Echo, reverb, delay and filtering.** Example: King Tubby, "Silver Bullet", a remix of Ken Boothe's "Silver Words": drum and bass with dropouts, filtering and echo (p. 118). Measure: reverb and delay length.
- **Built for the dance floor.** Dub is the moment "when excess ornamentation is stripped away to emphasize the elemental power of the rhythm pattern" (p. 63).

This supports reading dub as an extreme edge of reggae: the genre's own rhythm section intensified and the song stripped away, rather than a lean towards another genre.

**Genre tags for the reggae roster:** every band scores 0.96–1.00 for reggae, so the reggae label does not separate positions. A separate dub score does: Scientist and Augustus Pablo 1.00, King Tubby 0.98, Prince Jammy 0.98, Lee Perry 0.94, Linton Kwesi Johnson (dub poetry) 0.89, against the roots singers (Johnny Clarke 0.41, Gregory Isaacs 0.27, Dennis Brown 0.19) and Bob Marley and the Wailers at 0. Errol Thompson (0.14) and Sylvan Morris (0) are the exceptions, because tags attach to an artist's own releases and these engineers worked mainly on other people's records.

**The listener view of reggae and dub** (Every Noise at Once, frozen December 2023; 17 pages, 2,501 artist entries, 1,669 artists):

- **The books' pop edge is the listeners' prototype.** Bob Marley and the Wailers are #1 in both reggae and roots reggae, the hub genres (only 4–5% of their artists appear nowhere else). The books place Marley at the international, song-based edge and the engineers at the centre; listeners reverse this. Current focus follows Marley's line: Damian Marley, SOJA, Inner Circle, Protoje.
- **The listeners' "dub" is not the engineers' dub.** The dub page is led by Eek-A-Mouse, John Holt, Althea and Donna, Burning Spear, The Viceroys and The Upsetters: mostly vocal records. The engineers come lower: Lee Perry #8, Augustus Pablo #12, King Tubby #17, Scientist #34, Prince Jammy #43 (#10 in uk dub). Errol Thompson and Sylvan Morris do not appear, for the same reason they barely register in the tag data: their work is credited on other artists' records.
- **The roots singers.** Gregory Isaacs is #1 in lovers rock and #4 in roots reggae; Dennis Brown #8 in lovers rock; Johnny Clarke much lower (roots reggae #116).
- **Dub leans outwards in three directions, as Veal's coda says it should.** (1) UK sound-system dub: uk dub and dub reggae (Mad Professor, Brother Culture, Alpha Steppa, Vibronics), whose neighbours include electro dub and afro house. (2) Post-punk: experimental dub (Adrian Sherwood and On-U Sound, African Head Charge, Jah Wobble, New Age Steppers), 86% of it unique to that page, with trip hop nearby. (3) Electronic music: dub techno (Rhythm & Sound, Moritz Von Oswald, STL, GAS, Andy Stott), whose neighbours are microhouse, minimal techno and outsider house, and beyond it ambient dub techno. This is dub as a process carried into other genres, the edge of reggae that leans furthest away.
- **Dub poetry is an island.** Linton Kwesi Johnson is #1, with Prince Far I, Mutabaruka, Benjamin Zephaniah and Oku Onuora; 91% of its artists appear nowhere else, and apart from dub its "nearby" genres are unrelated (children's music, comedy rap), a sign it has no real neighbours.
- **Old and new labels again.** Dancehall is current focus (Burna Boy, Sean Paul, Popcaan, Vybz Kartel); the 1980s–90s Canon has its own "old school dancehall" page (Cocoa Tea, Super Cat, Sugar Minott, Garnett Silk). Listeners' "ska" is mostly ska punk (Rancid, Ska-P, Less Than Jake), with 2 Tone in "ska revival" (Madness, The Specials, The Selecter).
- **"Traditional" names a style, not a period.** The traditional ska page is not the 1960s Jamaican originals but present-day bands playing in that style around the world (Chris Murray, Two Tone Club, Los Granadians del Espacio Exterior, The Oldians, Victor Rice). It shares 66 artists with ska revival and 20 with ska, and only 2 with rocksteady. The Jamaican originals (The Skatalites, Prince Buster, Desmond Dekker) appear instead on the ska revival and rocksteady pages. A heritage label can gather a living revival scene rather than the Canon it names.

**Audio positions for the reggae roster** (AcousticBrainz): the audio supports the books, not the listeners. The five acts nearest the genre's average are all dub: Augustus Pablo (0.32), King Tubby (0.36), Errol Thompson (0.41), Scientist (0.59) and Lee Perry (0.64). The roots singers are further out (Gregory Isaacs 0.77, Dennis Brown 0.85, Johnny Clarke 0.88), and Bob Marley and the Wailers are furthest of all (1.38), at the edge. Mean magnification is +0.26 for the dub acts and −0.32 for roots, song-based and other acts. The most magnified is Scientist (+0.91), the 1980s generation, ahead of King Tubby (+0.56): dub, too, increases in its own direction. Lee Perry scores −0.54 because his catalogue as an artist is full of vocal productions, so it measures his whole output as a producer rather than his dub records. Sylvan Morris has only one song and is not placed.

# Traits going mainstream

This case study tracks how a characteristic that defined one genre leaked into popular music in general, and how fast. It shows the pop edge working in reverse: instead of a genre borrowing from pop, pop borrows from a genre until the trait no longer marks the genre.

## Example 1: loud-quiet dynamics

- **The trait:** quiet verses alternating with loud choruses.
- **Origin:** usually credited to the Pixies in the late 1980s. Kurt Cobain said he was trying to rip off the Pixies when writing "Smells Like Teen Spirit" (1991).
- **Spread:** taken up across grunge, then became a common shape for 1990s rock and pop in general, even as grunge itself grew more varied.
- **What to measure:** loudness contrast between sections of a song, and how common that contrast is in chart music year by year.

## Example 2: sped-up, edited breakbeats

- **The trait:** a sampled break, such as the Amen break, sped up and re-edited into complex patterns. It was the defining feature of jungle and early drum and bass in the early 1990s.
- **Spread:** within a few years it appeared in mainstream pop and rock. David Bowie's *Earthling* (1997) is one marker.
- **What to measure:** tempo and drum-onset density, and when edited breakbeats first appear in chart music.

## Method

1. Define each trait so it can be measured, plus a check by ear.
2. Find its earliest well-documented examples within the genre.
3. Track how often it appears in chart music year by year, using audio features for chart songs.
4. Mark the point where critics stop treating it as belonging to the genre.
5. Give two or three listening examples, with times, for each stage: origin, genre standard, mainstream.

**Charts:** track both the UK and US charts and compare them. Artists crossed between the two markets a lot, so neither chart alone tells the whole story, and the comparison may show which market took up each trait first.

**Audio features:** AcousticBrainz for the broad year-by-year picture (free, covers hit songs, frozen in 2022, whole-track averages only). A sample of a few hundred songs is analysed section by section to measure contrast such as loud-quiet dynamics.

## Sources

To find: writing on the Pixies' influence and loud-quiet form, and on jungle's breakbeat editing and its spread into pop.

## Another example from the books

**Metal guitar in 1980s pop.** Walser describes metal guitar sounds spreading into pop and advertising: Eddie Van Halen's solo on Michael Jackson's "Beat It" (1982), Run-D.M.C. and Aerosmith's "Walk This Way" (1986), Tone Loc's "Wild Thing" (1989), and even US Army adverts. By the mid-1980s metal guitar was used "to evoke danger, intensity, and excitement" outside metal (*Running with the Devil*, p. 15). Like loud-quiet dynamics, a genre trait became a general sound of popular music.

## Precedents and theory

- **Chart studies of song form are a ready model.** Von Appen and Frei-Hauenschild measured the share of AABA and verse-chorus forms among US No. 1 hits from 1952 to 1982: AABA dominated for over forty years, revived in the early Beatles songs, then declined. Summach (700 Billboard Top 20 songs, 1955–1989) and Ensign (402 Top 20 songs from 1990) traced the prechorus and postchorus the same way (von Appen 2020, pp. 91–106). Loud-quiet dynamics and edited breakbeats can be traced through the charts using the same design.
- **Absorption into the mainstream is a recognised process.** Holt's "mainstream dialectics" (2007, pp. 24–25) and Osborn's "experimental dialectic" (2010, pp. 28–35) both describe genre or experimental innovations being taken up by the mainstream, often followed by a backlash of simpler forms, as punk and disco followed prog rock.

## The listener view: grunge and its mainstream

Every Noise at Once (frozen December 2023): alternative rock, grunge, underground grunge, grunge pop, post-grunge and indie rock.

- **The source and the hit.** Pixies are alternative rock #17; Nirvana are grunge #1. In listening, the band whose loud-quiet dynamic was taken up sits in the broad alternative rock page, while the band that took it into the mainstream heads its own genre.
- **The origin scene leans to punk.** Underground grunge (Skin Yard, U-Men, The Gits, 7 Year Bitch, Seaweed) is 84% unique to its page, with hardcore, noise rock and anarcho-punk nearby: the pre-mainstream Seattle scene before the trait went mainstream.
- **The mainstreamed descendant joins metal's pop edge.** Post-grunge (Linkin Park, Foo Fighters, Nickelback, Korn, Limp Bizkit, Three Days Grace, Creed) shares only 17 artists with grunge but 101 with alternative metal and 73 with nu metal. Once mainstream, the trait's carriers are listened to with nu metal, the "abject" pop edge of metal in Smialek's account: the end point of mainstreaming is a shared mass audience across two genres.
- **The forgotten pop edge.** Grunge pop (Marvelous 3, Black Lab, Splender, Flickerstick) is a 100% island of late-1990s bands whose nearby genres are unrelated: the most commercial version of the trait is the least remembered.
- **Alternative rock as the hub.** Alternative rock shares artists with rock (54), indie rock (39), grunge (35), alternative metal (31), noise pop (29) and post-grunge (23): the broad category through which traits pass on their way to the mainstream. Shoegaze bands are inside it but low: Cocteau Twins #37, Slowdive #43, My Bloody Valentine #75, Lush #143, Ride #161.

# Genre spin-offs

Status: idea, not yet chosen for full development.

This case study looks at bands that began in one established genre, or in no clear genre at all, and are now treated as central to a genre that formed later. It shows genre being applied backwards: the band's music stayed the same, but the category caught up with it.

## Examples

| Band | Seen at the time as | Now central to | Key records | Notes |
| --- | --- | --- | --- | --- |
| Talk Talk | Synth-pop, then an oddity without a genre | Post-rock | *Spirit of Eden* (1988), *Laughing Stock* (1991) | The term "post-rock" only arrived in 1994, from Simon Reynolds. The clearest case: reviews at release and the later canon tell very different stories |
| Slint | Part of the Louisville hardcore scene | Post-rock and math rock | *Spiderland* (1991) |  |
| Bauhaus | Post-punk | Goth | "Bela Lugosi's Dead" (1979) | Goth became a named genre after the fact |
| Early shoegaze bands | Indie, noise pop, dream pop | Shoegaze | See the Shoegaze roster tab | Several well-known shoegaze bands were placed in other genres before the label took hold |

## Method

1. Collect reviews from the time and later retrospective writing for each band.
2. Track the genre labels and comparisons used, year by year, using the same phrase-tracking method as the shoegaze vocabulary page.
3. Mark the point when the new genre name first appears, and when the band is first described as part of it.
4. Compare the band's genre tags in MusicBrainz, Discogs and Last.fm, which reflect today's view, with the labels used at the time.
5. Give timed listening examples of the features the new genre later claimed as its own.

## Evidence from the books

- **Techno named by a record compilation.** In 1988, Neil Rushton's compilation *The House Sound of Detroit* was renamed *Techno! The New Dance Sound of Detroit* to set it apart from Chicago house; before that, Detroit music was often treated as a kind of house (Butler, *Unlocking the Groove*, p. 45).
- **Shoegaze named only as it ended.** The bands were "indie" or "The Scene That Celebrates Itself" while active; "shoegaze" became the accepted name later, and a positive one only in the 2000s (Reynolds pp. 381–382; Pinkard pp. 141–142).
- **"The sui generis artist becomes a genre."** Reynolds's phrase for how one band's new sound becomes a template for imitators, which he calls "positive unoriginality" (pp. 375–376).
- **Heavy metal as a label before a genre.** "Heavy metal" was an adjective in the rock press in the late 1960s and became a noun, and so a genre, in the early 1970s (Walser p. 7).

## Theory

- **Practice comes before naming.** Fabbri: "some of the most relevant conventions defining a genre tend to operate before a name for the genre is agreed upon", and naming then makes conventions visible and creates new ones (2012, p. 187). He notes that Led Zeppelin "were initially dubbed a 'heavy rock' band", and "heavy metal" became the genre name later (p. 186 n. 25).
- **How a new genre is declared.** Fabbri suggests that critics, with their analytical knowledge, may hear a new piece as an acceptable variant of an existing genre, while audiences hear it as so unusual that a new genre is needed (p. 184). This gives a mechanism for spin-offs to test in reviews: when do critics stop calling something a variant?
- **Origins are chosen in hindsight.** Brackett: when a recording "is retrospectively figured as the origin of a genre, it is thus figured on the basis of its citation as the origin in the present" (2016, p. 13). Talk Talk's place in post-rock is a clear case.
- **Even the founders disagree.** Saunders claims to have split house from Knuckles's disco-based "Warehouse music" (2007, pp. 11–13), while Butler gives Knuckles the central role (2006, pp. 39–40).

## The listener view: slowcore and post-rock

Every Noise at Once (frozen December 2023): slowcore, post-rock, instrumental, american, british, cinematic and ambient post-rock, and art rock.

- **Slowcore is shoegaze's closest spin-off in listening.** Slowcore shares 11 artists with dream pop and 10 with shoegaze, more than with any other genre. Duster is #1, then Mazzy Star #3, Low #6 and Mojave 3 #8, the band Slowdive's members formed after Slowdive; Red House Painters #18, Galaxie 500 #19, Codeine #37.
- **Post-rock's name has passed to a later prototype.** The post-rock pages are led by the crescendo-based instrumental style: Explosions In The Sky are #1 on three post-rock pages and #2 on the main one, after Sigur Rós; Mogwai #4 (#1 in british post-rock). The bands the term was first used for rank lower: Bark Psychosis, whose album Hex Simon Reynolds was reviewing when he used the term, are british post-rock #4 but post-rock #48; Tortoise #28; Slint #15.
- **Talk Talk are filed as new wave, not post-rock.** The band credited with starting post-rock is absent from post-rock, art rock and slowcore alike. They are filed under new wave (#43) and new wave pop (#71): listeners place a band by its biggest records, the early-1980s hits, not by the late albums that started a genre. An originator outside the genre it started, in listening, is the strongest form of the originator-is-not-prototype pattern.
- **Post-rock's own edges.** Instrumental post-rock shares 9 artists with post-metal; ambient post-rock's neighbours are compositional ambient and ambient guitar; cinematic post-rock leans towards soundtrack music. Swans appear in post-rock (#7), shoegaze, dream pop and noise pop: a band that bridges several spin-off routes.
- **"Art rock" to listeners means 1970s album rock.** Radiohead #1, then Pink Floyd, David Bowie, Supertramp, Electric Light Orchestra and Kate Bush; it shares 30 artists with progressive rock and only 3 with alternative rock.
- **Shoegaze bands inside britpop.** The britpop page is Oasis #1, Blur #2 and The Verve #3 (also #3 on the shoegaze page), then The Stone Roses #7, Pulp #9 and The La's #10; Suede, often credited with starting Britpop, are only #26. Three roster bands appear in it from their later, post-shoegaze records: Lush #41, Ride #59, The Boo Radleys #93. Slowdive, My Bloody Valentine, Chapterhouse and Swervedriver do not. Listeners' britpop is a broad "British guitar pop" category: it also takes in Madchester, 2 Tone (Madness, The Specials) and 2000s indie (The Libertines, Kasabian).
- **"Britpop revival" is a new scene, not a return.** It shares only one artist with britpop (Liam Gallagher) and ten with English indie rock: Circa Waves, The Snuts, The Lathums. Like "techno rave" and "traditional ska", an old name gathers a new generation.

# Review pilot

# Review pilot: shoegaze

The aim is to build data sets from reviews showing how bands and records refer to each other: who is used as the reference point, how that changes over time (canonisation), and which bands outside the genre are cited consistently (outside influence). The pilot tests the whole chain on shoegaze before scaling up to metal, house and reggae.

## Steps

1. **Collect** reviews of the pilot albums below, from the time and retrospective, saved as files on your own computer.
2. **Extract** every reference to another band or record with a language model, using the schema below, keeping the sentence it comes from.
3. **Check by hand** a sample of about 150 references, and measure how often the model agrees with you on each field.
4. **Revise** the schema and instructions where agreement is low, then scale up.

## Sources

| Source | Period | Access | How we collect |
| --- | --- | --- | --- |
| Rock's Backpages (NME, Melody Maker, Sounds, Select, Vox, Q) | Reviews from the time, 1988–1996 | University subscription | Save each review page by hand; no bulk downloading |
| Pitchfork, including Sunday reviews of older albums | 1996 onwards; retrospective for the first wave | Open | Saved pages, or a script if the site allows it |
| AllMusic | Mostly retrospective | Open | Saved pages; also its "influenced by" and "followers" lists |
| The Quietus, including reissue and anniversary pieces | 2008 onwards | Mostly open; some subscriber-only | Saved pages |
| Sputnikmusic | 2000s onwards | Open | Saved pages |

**Copyright.** Full review texts stay on your own computer, never in the GitHub repo or on the site. The repo and site hold only the extracted references, with a short evidence quote and a citation for each.

**Saving files.** One folder per source; file names in lowercase with hyphens: artist, album, outlet, date, e.g. `slowdive-souvlaki-melody-maker-1993-05.html`. Write the publication date into the name when the page does not show it clearly.

## Pilot albums

First-wave albums (reviews from the time and later), reunion albums (where the canon is restated), and revival albums (where the canon is cited by others). The list is also in pilot\_albums.csv.

| Artist | Album | Year | Why included |
| --- | --- | --- | --- |
| My Bloody Valentine | Isn't Anything | 1988 | Originator |
| My Bloody Valentine | Loveless | 1991 | Originator; the canonical record |
| The Telescopes | Taste | 1989 | Experimental edge |
| Pale Saints | The Comforts of Madness | 1990 | Core |
| Ride | Nowhere | 1990 | Core / rock edge |
| Ride | Going Blank Again | 1992 | Core / rock edge |
| Slowdive | Just for a Day | 1991 | Archetype |
| Slowdive | Souvlaki | 1993 | Archetype; canonised later |
| Chapterhouse | Whirlpool | 1991 | Dance edge |
| Swervedriver | Raise | 1991 | American rock edge |
| Swervedriver | Mezcal Head | 1993 | American rock edge |
| Lush | Spooky | 1992 | Pop edge |
| Lush | Split | 1994 | Pop edge; turn to Britpop |
| Moose | ...XYZ | 1992 | Country edge |
| Catherine Wheel | Ferment | 1992 | Wider circle |
| Curve | Doppelgänger | 1992 | Wider circle |
| The Boo Radleys | Everything's Alright Forever | 1992 | Wider circle |
| Kitchens of Distinction | The Death of Cool | 1992 | Wider circle |
| Drop Nineteens | Delaware | 1992 | American core |
| Medicine | Shot Forth Self Living | 1992 | American wider circle |
| Swirlies | Blonder Tongue Audio Baton | 1993 | American wider circle |
| The Radio Dept. | Lesser Matters | 2003 | Revival |
| Ulrich Schnauss | A Strangely Isolated Place | 2003 | Revival, electronic |
| M83 | Dead Cities, Red Seas & Lost Ghosts | 2003 | Revival, electronic |
| Jesu | Jesu | 2004 | Revival, metal edge |
| Autolux | Future Perfect | 2004 | Revival |
| Asobi Seksu | Citrus | 2006 | Revival |
| A Place to Bury Strangers | A Place to Bury Strangers | 2007 | Revival |
| A Sunny Day in Glasgow | Scribble Mural Comic Journal | 2007 | Revival |
| Deerhunter | Microcastle | 2008 | Revival |
| The Pains of Being Pure at Heart | The Pains of Being Pure at Heart | 2009 | Revival, pop edge |
| Beach House | Teen Dream | 2010 | Revival, dream pop edge |
| No Joy | Ghost Blonde | 2010 | Revival |
| Ringo Deathstarr | Colour Trip | 2011 | Revival |
| DIIV | Oshin | 2012 | Revival |
| Deafheaven | Sunbather | 2013 | Revival, black metal edge |
| Nothing | Guilty of Everything | 2014 | Revival |
| Spirit of the Beehive | Pleasure Suck | 2018 | Revival |
| bdrmm | Bedroom | 2020 | Revival |
| My Bloody Valentine | m b v | 2013 | Reunion |
| Swervedriver | I Wasn't Born to Lose You | 2015 | Reunion |
| Slowdive | Slowdive | 2017 | Reunion |
| Ride | Weather Diaries | 2017 | Reunion |

Also worth saving where they exist: reissue and anniversary reviews of Loveless, Souvlaki and Nowhere, which show canonisation directly.

## Reference schema (draft)

One row per reference from a review to another band, record or song.

| Field | What it records | Values |
| --- | --- | --- |
| review | Outlet, critic, date, the band and record under review | From the file |
| target | The band, record or song referred to, linked to MusicBrainz | Roster bands listed in advance; others added as found |
| relation | What kind of reference it is | sounds like; descends from (influence or lineage); benchmark (the target as the measure); derivative (the imitation charge); contrast (unlike the target); peer or scene; incidental (members, tours, labels, producers) |
| stance to the reviewed work | Whether the reference praises or criticises the record under review | positive; negative; neutral |
| status given to the target | How the target itself is treated | canonical; respected; neutral; dismissed |
| claimant | Who makes the link | critic; the band, quoted; press release or label |
| strength | How firmly it is said | asserted; hedged ("some have compared") |
| evidence | The sentence the reference comes from | Short quote |

The two separate stance fields are the safeguard against misreading negative references: "a pale imitation of Slowdive" is negative about the record under review but treats Slowdive as canonical. A canon score for each band and record, year by year, counts how often it is used as a benchmark or canonical reference in reviews of *other* bands.
