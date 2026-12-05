# Meshuggah: Rhythmic Cycles and Shifting Accents

Nov 19, 2026 · @Scott McLaughlin

## Overview

Meshuggah's rhythmic signature is one idea used with great discipline: a riff of odd length repeats against a pulse that never stops being 4/4. The riff and the bar drift apart, then come back together, so the listener feels a steady groove and constant displacement at the same time.

Three layers do the work:

- **The grid.** Cymbals (hi-hat, ride or china) and the snare keep a plain 4/4 at a steady tempo.
- **The cycle.** Guitars, bass and kick drum play the riff in unison. Its length is not a multiple of the bar, so it starts on a different beat each time.
- **The phrase.** At a phrase boundary, usually after segments of 8, 16 or 32 bars ([Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html)), the riff is cut short and restarts on the downbeat. That reset is how the band keeps the music anchored.

Most of the music is not in odd time signatures. It is in 4/4 with odd-length material on top. That distinction is the key to analysing it.

## The grid: what holds the 4/4

The 4/4 lives in the cymbals and snare, not in the riff. Tomas Haake's hands keep time while his feet follow the guitars.

| Layer | Typical role | What to listen for |
| --- | --- | --- |
| Hi-hat / ride / china | Steady quarter or eighth notes | This is your bar counter |
| Snare | Backbeat, often on beat 3 (half-time feel) | Marks the middle of each bar |
| Kick drum | Doubles the guitar rhythm | Moves with the riff, not the bar |
| Guitars and bass | The riff cycle | Accents land on shifting beats |

The half-time snare on beat 3 makes many tracks feel slower than their written tempo. Counting along with the cymbals, not the snare, is the fastest way to find the bar line.

The bar lines matter because the reset at phrase ends only makes sense against them. Without a fixed grid there would be no tension and no release.

## Riff cycles: the arithmetic

A riff of length R against a bar of length B only realigns after their lowest common multiple. Measure both in the same unit, usually sixteenth notes (a 4/4 bar = 16).

```latex
\text{realignment} = \operatorname{lcm}(R, B) \qquad \text{offset of cycle } n = (n \times R) \bmod B
```

**Worked example: a 23-sixteenth riff in 4/4.** 23 and 16 share no factor, so natural realignment takes 23 × 16 = 368 sixteenths, which is 23 bars. Each repeat starts 7 sixteenths later in the bar than the last.

| Cycle | Starts at sixteenth | Lands on |
| --- | --- | --- |
| 1 | 0 | beat 1 |
| 2 | 7 | 2 "a" |
| 3 | 14 | 4 "&" |
| 4 | 5 | 2 "e" |
| 5 | 12 | beat 4 |
| 6 | 3 | 1 "a" |
| 7 | 10 | 3 "&" |
| 8 | 1 | 1 "e" |

The band rarely waits 23 bars. Instead they truncate at the phrase:

- **4-bar phrase (64 sixteenths):** two full cycles (46), then 18 sixteenths of a third, then reset.
- **8-bar phrase (128):** five full cycles (115), then a 13-sixteenth fragment, then reset.

That truncated last cycle is where the ear hears the "snap back" to the downbeat. When transcribing, find the fragment length first: it tells you the riff length.

**How to read the grids.** Each row is one bar of 4/4, each cell a sixteenth note. Colour bands are successive riff cycles; the numbered cell is where each cycle starts. Drift shows as the numbered cells stepping across the columns.

&#91;embedded content: Typical pattern · odd cycle truncated at the phrase\]

The start cells walk across the beat (1, 2a, 4&, 2e, 4…) until the fragment forces a reset.

&#91;embedded content: Typical pattern · odd cycle extended with a tail\]

Truncation and extension are mirror images: one cuts the last cycle short, the other stretches it, and both land the riff on the next phrase's downbeat.

## Accent displacement

The shifting accent comes from where the riff's strong notes fall, not from the riff simply being long. A riff is usually built from small cells, and each cell's first note is the accent.

- **Kick-guitar unison.** The kick doubles every palm-muted chug, so accents hit with full weight and the drums seem to play "against" the cymbals.
- **Rests as accents.** Silences inside the riff are as important as notes. A rest where the ear expects a hit makes the next note feel early.
- **Cell grouping.** Riffs are often heard as groups of 3s and 2s, or 3s and 4s (for example 3+3+2+3+3+4 sixteenths). The group boundaries are where accents land.
- **Drift across the beat.** Because the whole riff is an odd length, the same accent lands on a downbeat in one bar and an off-beat "e" or "a" in the next.

A useful test: tap the cymbal pulse with one hand and the riff accents with the other. Where your hands coincide, the riff is "in phase"; where they split, it is displaced.

## Attack-level grids: riff against cymbals

These grids show every kick-and-guitar attack at the smallest unit the analyst counts, against what the cymbals and snare are reported to play. Attack series come from [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) (via a [full-text copy](https://studylib.es/doc/9359965/rhythmic-deviance-in-the-music-of-meshuggah)). Capuzzo does not give the attacks inside the tails, so those cells are left blank rather than guessed.

&#91;embedded content: Attack level · Rational Gaze\]

Capuzzo reports a crash on every quarter and the snare on beat 3. Against that, the 6-4-6-4-5 attacks land on a downbeat only at the start and at bar 7, beat 2.

&#91;embedded content: Attack level · Obsidian\]

The 15-group is a steady run of dotted eighths, which suggests a quintuple meter of its own. The single one-sixteenth attack in each 13-group breaks that run. Capuzzo notes the drums project nothing above the beat here.

&#91;embedded content: Attack level · Dancers to a Discordant System\]

Each 60-unit statement shrinks from 21 to 20 to 19 units, so the riff seems to speed up while the pulse stays put. Capuzzo counts 12 units to a measure, and the article's unit is garbled in the copy used. Check whether a unit is a sixteenth or an eighth against the journal version or a recording. On that count, statements start on the downbeats of m. 1, 6 and 11, and the tail lands on m. 16.

## Techniques catalogue

| Technique | How it works | Effect |
| --- | --- | --- |
| Odd-length cycle over 4/4 | Riff of, say, 13, 21 or 23 sixteenths repeats against a fixed bar | Constant drift against a stable pulse |
| Phrase truncation | Last cycle cut short so the riff restarts on bar 1 of the next phrase | Release; keeps the song anchored |
| Additive cells | Riff built from units of 2, 3 and 4 that grow or shrink between repeats | Riff seems to mutate while staying recognisable |
| Layered cycles | Two parts (e.g. rhythm guitar and lead, or kick and guitar) run cycles of different lengths | Polymetre inside the polymetre |
| Half-time illusion | Snare on beat 3 while subdivisions stay fast | Huge, slow groove at a high tempo |
| Implied metric shift | A repeated grouping (e.g. dotted eighths) suggests a new tempo without one | Feels like a tempo change; the cymbals prove it isn't |
| Static pitch | Riffs often sit on one low note or a small cluster | Rhythm becomes the main melodic material |

The last row matters for analysis. With so little pitch movement, the rhythm carries the form, so riff identity is defined by its rhythmic profile.

## Edge cases: where the standard model breaks

The "odd riff drifts, then gets truncated" model covers most riffs, but the literature documents many exceptions. These are the ones worth studying closely.

| Edge case | Example | What happens | Source |
| --- | --- | --- | --- |
| Riff tiled to fit the phrase exactly | "Rational Gaze" | 4 × 25 + 28 = 128 sixteenths: an extended "tail", not a truncation, fills 8 bars | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852); [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Truncation by a fixed amount | "Stengah" (0:16–0:48) | 5 × 11/8, then a sixth bar cut by one quarter to 9/8 = 64 eighths, aligning with a four-bar hypermeter | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Mixed meter that fits the bar, no drift | Catch Thirtythree, "Autonomy Lost" | Kick, snare and guitars group as 9+9+9+5 eighths = exactly 4 bars at 120 bpm; repeated about five minutes | [Nieto 2013](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) |
| The grid itself is irregular | Catch Thirtythree, "Sum" coda | Cymbals play 4/4, 4/4, 4/4, 2/4 while drums and guitars play 4 × 7/8; both total 14 quarters | [Nieto 2013](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) |
| Snare joins the riff, not the grid | Catch Thirtythree, section 2 | Snare and kick together articulate 7/8 + 9/8 over the cymbal 4/4, so no backbeat anchors the bar | [Nieto 2013](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) |
| Backbeat removed | "The Paradoxical Spiral" | Snare hits on beat 3 omitted and pitch changes fall at 3, 1, 2, 2 bars, so no meter is heard above the quarter pulse | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Cymbal grid changes level | "Bleed" (\~1:25) | Cymbals move from quarters to eighths and the meter becomes less explicit | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| Riff starts "in the middle" | "Pineal Gland Optics", "Pravus" | The riff's perceived beginning is not its first note, so the downbeat realigns with a mid-point | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| Restart mid-segment | "Pravus" (2:31–3:00) | 7-quarter riff (3+4) restarts at bar 9 of 16; at bar 17 the rhythm carries over while the pitches change | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| No repeating riff at all | "Pineal Gland Optics" verse | Groupings of 21+19+21+11+21+19+16 sixteenths | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| Shrinking iterations | "Dancers to a Discordant System" | One 60-unit riff split into 21, 20, 19, then a 12-unit tail; realigns every five bars, giving 5+5+5+1 against 4+4+4+4 | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Internal "hiccup" | "Obsidian" | 4 × (13+15) + 16 = 128; the 13-group (3,3,3,1,3) has a one-sixteenth hiccup the even 15-group lacks | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Riff crosses section boundaries | "Do Not Look Down" | 17-eighth riff, no tail; 17 mod 8 = 1 so each onset shifts one eighth; runs 578 eighths across three sectional boundaries | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Never resolves; studio fade | "Demiurge" | 102-sixteenth riff shifts six sixteenths per statement; would realign only after 816 (51 bars), but fades out at bar 36 | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| One riff for a whole song | "God He Sees In Mirrors" (Immutable, 2022) | A single rhythmic idea runs the entire song, a "hyperriff" | Shann 2025 (uploaded thesis) |
| No small-scale repetition | I (2004) | Repetition only over long spans, e.g. a 32-quarter pattern at 3:35; section B has no symmetrical sub-units | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Programmed drums | Catch Thirtythree (2005) | Drums programmed rather than played; Shann excludes it from his corpus for this reason | [Smialek 2008](https://escholarship.mcgill.ca/downloads/5m60qt84n); Shann 2025 |

Three of these exceptions, drawn the same way as the typical grids above:

&#91;embedded content: Edge case · mixed meter that fits the phrase\]

Unlike the typical grids, the numbered starts fall in the same places every four bars: the complexity sits inside the unit, not across phrases.

&#91;embedded content: Edge case · irregular cymbal grid\]

Here the 4/4 reference itself bends: the cymbals drop to a 2/4 bar so the grid, not the riff, gives way.

&#91;embedded content: Edge case · riff that never realigns\]

The riff is too long to realign inside the song, so the studio fade, not the rhythm, ends the tension.

Three quotes frame these exceptions:

- On I, Pieslak writes that "the guitars and bass part can no longer be grouped into small-scale, repeated patterns."
- Capuzzo argues that in tailed riffs "the standard overpowers the deviant, since the tails lengthen or shorten the riffs."
- On mid-riff starts, Lucas says: "Aurally, the reinterpretation of middle as beginning is relatively clear." (¶33)

Capuzzo's unit for "Dancers" should be checked against the article; 60 units in five bars implies 12 per bar (triplet eighths).

## Debates: how to hear it

The sources disagree on whether this is polymetre or simply 4/4 with long riffs. How you transcribe depends on which side you take.

| Position | Who | Key claim |
| --- | --- | --- |
| Large-scale odd meter over 4/4 | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) | Three techniques: large-scale odd time signatures, mixed meter and metric superimposition |
| Deviance from a standard | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) | The riff is "deviant" against a "standard" 4/4 hypermeter; the standard usually wins |
| It depends on the listener | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) | Avoids a single label: polyrhythm, rhythmic dissonance or "weird 4/4" can all fit (¶10) |
| Quaternary only | Shann 2025 (uploaded thesis) | Riffs are best read purely in 4/4 hypermeter; the band headbangs on beats 1 and 3 throughout |
| The steady pulse as anchor | [Nieto 2013](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) | The cymbal grid lets a listener get lost and find the way back |

**What the band says.** The musicians consistently reject the "math metal" reading:

- Hagström (Decibel, 2005, quoted in Shann): "Everything we do is based around a 4/4 core."
- Hagström (Premier Guitar, 2012, quoted in Shann), on Koloss: "there is no one formula that everything we do follows."
- Haake (2005 interview, quoted in Smialek) on how I was jammed and assembled: "There is not a pattern or anything."

**Calculation versus randomness.** [Smialek 2008](https://escholarship.mcgill.ca/downloads/5m60qt84n) tests those denials against the scores of I and Catch Thirtythree. He finds deliberate-looking motivic patterning, where "small motivic cells are extensionally combined, creating and thwarting musical expectations." He leaves open whether this came from planning or from spontaneous creation in the studio.

**The listener's anchor.** Nieto's summary of the cymbal grid is the practical takeaway: "you can always come back by listening to the steady cymbals."

For analysis, the choice matters most in transcription. Notating in 4/4 shows the drift the band hears; notating in 25/16 or 23/16 shows the riff's own structure, as Pieslak does.

## Case studies

Figures below come from the cited analyses. Songs marked "unverified" have no published count in these sources.

| Song | Album (year) | Published analysis | Source |
| --- | --- | --- | --- |
| Humiliative | None (1994) | Guitars and bass in 5/16 over a common-time cymbal and snare pattern; an early instance of superimposition | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Future Breed Machine | Destroy Erase Improve (1995) | Unverified; good early listening example | — |
| New Millennium Cyanide Christ | Chaosphere (1998) | 23/16 riff cycle against 4/4 (0:00–0:25) | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Rational Gaze | Nothing (2002) | 4 × 25/16 + 28/16 = 8 bars; downbeat alignment only at the start and beat 2 of bar 7 | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852); [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Stengah | Nothing (2002) | 5 × 11/8 + 9/8 = 8 bars (0:16–0:48) | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Obsidian | Nothing (2002) | 4 × (13+15) + 16-sixteenth tail = 128 | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| I | I (2004) | Long-span repetition (e.g. 32-quarter pattern, 3:35–3:55) instead of short riffs | [Pieslak 2007](https://academic.oup.com/mts/article/29/2/219/1168852) |
| Catch Thirtythree | Catch Thirtythree (2005) | 9+9+9+5 eighths per 4 bars at 120 bpm; 7/8+9/8 motifs; 4 × 7/8 coda over 4+4+4+2 | [Nieto 2013](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) |
| Lethargica | obZen (2008) | 23-quarter riff (5+6+6+6) over a 16-bar segment, cut off at bar 17 | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| Pineal Gland Optics | obZen (2008) | 8-note pitch cycle against a 14-attack rhythm; realigns at bars 7 and 13 | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) |
| Bleed | obZen (2008) | Shifting groups; meter clear early, then obscured as the cymbals change | [Lucas 2018](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html); Shann 2025 |
| Do Not Look Down | Koloss (2012) | 17-eighth riff crossing section boundaries | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| Demiurge | Koloss (2012) | 102-sixteenth riff, fades before realigning | [Capuzzo 2018](https://academic.oup.com/mts/article/40/1/121/4976106) |
| God He Sees In Mirrors | Immutable (2022) | Whole song built on one riff | Shann 2025 |

Suggested order: start with Rational Gaze (easiest to hear), then New Millennium Cyanide Christ (to check the maths), then Bleed (hardest).

## How to analyse a track yourself

1. **Find the grid.** Count 1-2-3-4 with the cymbals. Note where the snare lands (beat 3 = half-time feel).
2. **Find the reset.** Listen for the moment the riff "snaps" back to a downbeat. Count bars between resets (usually 4, 8 or 16).
3. **Count the riff.** Count sixteenths from the riff's first note to its repeat. Check it by counting how far later the second repeat starts in the bar.
4. **Check the arithmetic.** Phrase length in sixteenths, divided by riff length, should leave the truncated fragment you hear.
5. **Mark the cells.** Write the riff as groups (e.g. 3+3+2+...) and mark accented notes and rests.
6. **Plot the drift.** Make a table of which beat each cycle starts on, as in the worked example above.

Notation tips:

- Write in 4/4 with the riff beamed across bar lines. Writing it in 23/16 hides the tension the band intends.
- Slowing audio to 50–70% without changing pitch makes counting much easier.
- A spreadsheet or grid paper with 16 columns per bar is a quick way to see the drift.

## Sources

- Pieslak, Jonathan. 2007. ["Re-casting Metal: Rhythm and Meter in the Music of Meshuggah."](https://academic.oup.com/mts/article/29/2/219/1168852) *Music Theory Spectrum* 29 (2): 219–45.
- Capuzzo, Guy. 2018. ["Rhythmic Deviance in the Music of Meshuggah."](https://academic.oup.com/mts/article/40/1/121/4976106) *Music Theory Spectrum* 40 (1): 121–37. Song details taken from a [full-text copy](https://studylib.es/doc/9359965/rhythmic-deviance-in-the-music-of-meshuggah); check against the journal version.
- Lucas, Olivia R. 2018. ["'So Complete in Beautiful Deformity': Unexpected Beginnings and Rotated Riffs in Meshuggah's obZen."](https://mtosmt.org/issues/mto.18.24.3/mto.18.24.3.lucas.html) *Music Theory Online* 24 (3).
- Nieto, Oriol. 2013. ["Rhythmic and Meter Explorations of a Complex Metal Piece: Meshuggah's Catch 33."](http://urinieto.com/wp-content/uploads/2013/08/RhythmSeminar-FinalProject-Nieto2013.pdf) Seminar paper, New York University.
- Smialek, Eric T. 2008. [*Rethinking Metal Aesthetics: Complexity, Authenticity, and Audience in Meshuggah's I and Catch Thirtythr33*.](https://escholarship.mcgill.ca/downloads/5m60qt84n) MA thesis, McGill University. Source for the Haake 2005 interview quote.
- Shann, Connor Brett. 2025. *Meditations on Chaos: Meshuggah's Long Form Riffs.* MA thesis, Florida State University (uploaded preview, pp. i–9; no public link found). Source for the Hagström interview quotes.

The Shann preview stops at chapter 2, so its riff-length tables (Appendix A) and the "God He Sees In Mirrors" analysis were not available to check.
