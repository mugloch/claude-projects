# Echome files inventory (from the user's folder listing, Dec 2026)

Total 3.9 GB. **This is a built Windows standalone app ("echome_pc"), not the Max source project.**

## What's there
| Item | Size | What it is |
|---|---|---|
| `echome_pc.exe` | 27 MB | The Windows app built from Max |
| `echome_pc.mxf` | 1.6 GB | Max "collective": **all the app's patches are packed inside this**, probably with embedded audio too, which would explain the size |
| `resources/` | 488 MB | The Max runtime (externals, packages, fonts, etc.): not Echome-specific |
| `index.html` + `chrome_files/` | 1.3 MB | The Chrome sensor-connect page (already analysed) |
| `samples/` | 220 MB | **Multisampled instruments**, one file per note (e.g. `piano_C1.wav`): accordion 15, celesta 12, cello 91, guitar 37, harp 26, marimba 10, percussion 79, piano 58 (some in a `mono/` subfolder), xylophone 8. Sources in `sample_sources.xlsx` |
| `sounds/MIDI_drones/` | 462 MB | 7 long drones (angel, cello, sunrise, aminor, bending, electrosoft, accordian) |
| `sounds/MIDI_metronomes/` | <1 MB | 4 clicks (click, pulse, vintage, woodblock) |
| `sounds/buffers/` | 199 MB | 21 textures, probably for granular/scrubbing (birds, bubble, dronesong, garden, symmetry, plus experimental pieces like NERACLIEN, XENISTRA) |
| `sounds/footsteps/` | 19 MB | 12 footstep recordings |
| `sounds/scenes/` | 981 MB | 143 field recordings from Freesound user **tomlija** (rain, dogs, trains, beaches…), with `_readme_and_license.txt` |
| `sounds/recordings/` | 23 MB | 4 dated recordings (2023–2025), probably captured in sessions with the app |

## What this tells us
- This newer app has **more sound worlds** than the studio patch analysed in `max-patch-analysis.md`: playable sampled instruments, drones, metronome pulses, textures, footsteps and field-recording "scenes".
- **No `.maxpat` source files are in this folder.** The studio patch's missing parts (`gong.maxpat`, `pfft-rain.maxpat`, `2d.wave-4x.wav`) aren't here either, so that patch is a different, probably older, version.
- The studio patch's dependency paths point to `~/Dropbox/Projects/echome/echome_studiosession`, so **the source patches probably live in the team's Dropbox**.

## Licensing (checked Dec 2026; not legal advice)
| Sounds | Source | Terms | OK for a public web page? |
|---|---|---|---|
| `sounds/scenes/` | Freesound pack "real?_world_recordings" by **Tomlija** (freesound.org/people/Tomlija/packs/10775/) | **CC BY 3.0** for every sound | **Yes, with credit**: name Tomlija, link the sounds or pack, link the licence, and say if they were edited (trimmed, compressed, processed). A credits section in the app covers it. |
| `samples/cello`, `samples/guitar` | **Philharmonia** Sound Samples | Free to use in any work, including commercial work, but **must not be made available "as is"**, i.e. not as samples or as a sampler instrument | **Uncertain.** A web page loads the raw files where anyone could download them, and a playable instrument is close to a "sampler instrument". Safer: process them (bake in effects or envelopes, or render phrases), ask Philharmonia, or use other cello/guitar samples. |
| `samples/` piano, harp, celesta, marimba, xylophone, accordion, percussion | **Not listed** in sample_sources.xlsx | Unknown | **Unknown: ask the team.** Some (e.g. percussion, harp) may also be Philharmonia. |
| `sounds/MIDI_drones`, `buffers`, `footsteps`, `metronomes`, `recordings` | Not documented; probably the team's own | Unknown | **Ask the team.** If they made them, they can decide. |

## For the browser version
- The audio as it stands (≈1.8 GB of WAV) is far too large for a web page. Load only what's used, converted to compressed formats (e.g. MP3/Ogg, mono where possible), and stream long drones and scenes rather than loading them up front.
- The instrument sets suit a Web Audio sampler well (one sample per note, filling the gaps by repitching), subject to the licensing above.
- Free alternatives with clear licences exist if needed (e.g. CC-licensed or public-domain piano and orchestral sample sets).

## Next things to get
1. **Source patches:** the Max project for echome_pc (`.maxpat` files), from the team's Dropbox. (Now partly solved: the extractor pulled all 10 patches out of the `.mxf`.)
2. **Where the unlisted samples came from**, and who made the drones, buffers and footsteps.
3. The Arduino sensor firmware.
