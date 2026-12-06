# Echome mapping reference (from the echome_pc app patches)

How the newer Echome app (echome_pc, Max standalone) turns motion into sound. Worked out from the 10 patches extracted from `echome_pc.mxf` (Dec 2026). This supersedes the older studio patch (`max-patch-analysis.md`) as the main reference. The purpose is to inform our own design, not to copy Echome.

## Patches found
| # | Patch | Role |
|---|---|---|
| 001 | echome: sensor monitor | Main window: audio on/off, output, recording, sounds folder, number of sensors and **number of phones**, Mira web link |
| 008 | per-user sensor input (phones) | Receives **phone orientation over OSC** (apps: GyrOSC, MultisenseOSC, Sensors2OSC) |
| 009 | per-user sensor input (sensors) | Receives Bluetooth sensors, either from the Chrome page (`from_chrome`) or a Node.js Bluetooth script (`echome.js`) that can also set the sensor's LED colour (R/G/B) |
| 003 | **echome: midi** | Sampled instruments, plus a drone and a metronome |
| 006 | **echome: buffer** | Scrubbing/looping through a sound file (textures) |
| 005 | **echome: scenes** | Same as buffer, for field recordings (no reverb) |
| 007 | **echome: footsteps** | Looping a footstep recording |
| 004 | sample-player voice | One voice of the instrument sampler |
| 002 | plate reverb | Effect |
| 010 | audio settings | Standard Max audio-status window |

Each user (sensor or phone) has its own copy of each sound world, a colour and a name. Any sensor can be assigned to any user. Each signal (tilt, roll, spin) can be switched off per user; it then reads 0 (spin has a settable default).

---

## 1. Input signals (the same for every sound world)
Confirmed by the phone version, which states the ranges:
| Name | Source | Normalised to |
|---|---|---|
| **TILT** (`pitch`) | pitch angle, ±90° (phone: ±π/2) | pitch ÷ 90° → **−1…+1** |
| **ROLL** | roll angle, ±180° (phone: ±π) | **sin(roll)** → −1…+1: 0 when level or upside down, ±1 on either side |
| **SPIN** (`compass`) | yaw/heading, ±180° (phone: ±π) | **\|yaw\| ÷ 180°** → **0…1**: 0 facing the reference direction, 1 facing the opposite way (left and right are treated the same) |
| **SPEED** | change in the three signals | per update: max(2·\|Δtilt\|, \|Δroll\|, \|Δspin\|), ×2, clipped 0–1, then `slide 2 5` (rises quickly, falls over a few updates). It's really **rotation speed**, and depends on the sensor's update rate |

- From Bluetooth sensors, values arrive as 0–127 and are converted with `/63.5 − 1`. Each signal is smoothed with a 10 ms ramp.
- **No acceleration, impact or position is used anywhere.** Everything comes from orientation and how fast it changes.
- Proximity and gesture (up/down) are received but **not used** by any sound.

---

## 2. echome: midi (sampled instruments)
Instruments: xylophone, celesta, marimba, piano, cello, harp, guitar, accordion, percussion, or **"multi"**.

### Which note
Orientation chooses a **position in a scale**:
1. **TILT gives the main scale step:** clip to ±0.8 (about ±72°), then map −0.8…+0.8 to 0…N steps. N is set by a "Sensitivity" slider (default 6, giving 0–7 steps).
2. **Add a second contribution, depending on whether the sensor is vertical:**
   - **Not vertical (|TILT| ≤ 0.7): SPIN (heading) adds 0…M steps.** Comment: "Direction controls note, but not at top or bottom". (Because spin is 0–1 but scaled as if −1…+1, in practice it adds the upper half of the range, M/2…M.)
   - **Vertical (|TILT| > 0.7), or tilt switched off: ROLL adds 0…M steps** instead. Comment: "Roll controls note at top and bottom". Heading is unreliable when pointing straight up or down, which is why it switches over.
   - M comes from the same slider (default 6, giving 0–3 steps).
3. **Scale step → note:** look up the step in the chosen scale (wrapping into higher octaves), starting from a base octave (default 4):

   | Scale | Notes (semitones) |
   |---|---|
   | major | 0 2 4 5 7 9 11 |
   | minor | 0 2 3 5 7 8 12 |
   | minor pent | 0 2 3 7 8 |
   | iwato | 0 1 5 6 10 |
   | niavent | 0 2 3 6 7 8 11 |
   | blues | 0 3 5 6 7 10 |

   (Which label goes with which list is my best reading of the menu order. The lists themselves are exact.)
4. **Octave changes:**
   - **Not vertical:** ROLL sets an extra octave from −1 to +1 ("Roll controls octave").
   - **Vertical:** **pointing up raises an octave, pointing down lowers one** ("Raise/lower octave at top/bottom").

### When a note plays
- **A note plays whenever the calculated note changes** (`change`). There's no strike: moving through orientations plays the notes you pass, giving a glissando or arpeggio.
- **SPEED limits how fast notes can follow each other:** minimum gap = 300 ms when slow down to 0 ms when fast (`speedlim`). The same value sets note length.
- **Loudness: SPEED → velocity 50–127** (100 ms smoothing). **Overall volume follows SPEED^0.6** (500 ms ramp), so it fades when still.
- **Reverb send = 0.4 − 2·|change in SPEED|**: steady movement gets more reverb, sudden changes less.
- **"multi" instrument:** SPEED, smoothed over 1 s, picks the instrument (×12, rounded): 1 xylophone, 2 celesta, 3 marimba, 4 piano, 5 cello, 6 harp, 7 guitar, 8 accordion, 9 percussion. More vigorous movement moves to a different instrument family.
- **Drone and metronome:** a looping drone file transposed to the chosen key, and a metronome click at a set BPM (default 120). **Neither is controlled by movement.** They're a backing/reference for the user to play over.

## 3. echome: buffer and echome: scenes (scrubbing through a recording)
Patch comment: *"Speed → loop length, Speed → amplitude, Pitch → playback speed, Roll → buffer loop point"*. The patch itself does this:
- The sound file is split into **three regions** (thirds), each played by its own looper (`karma~`).
- **ROLL crossfades between the three regions:** −1…0 fades region 1 → 2, 0…+1 fades region 2 → 3.
- **SPIN (heading) moves the loop position within each region**, so turning scrubs through the recording.
- **TILT sets playback speed: 0.7–1.3×**, so up to about ±5 semitones (with a settable glide time).
- **SPEED sets loop length:** faster movement gives shorter, grainier loops (length = loop-length setting × 1→0.1).
- **SPEED sets volume:** silent below 0.05, then rising on a curve (power 1.8). Stillness is silence.
- **Reverb when still (buffer only):** when SPEED drops below a threshold (default 0.1), the sound goes into reverb, so the last sound rings out.
- Scenes is identical but has no reverb and uses the field-recording folder.

## 4. echome: footsteps
- One footstep recording, looped with crossfaded loop points.
- **TILT sets playback speed: 0.5–1.5×**, and moves the loop start near the beginning of the file.
- **SPEED sets volume** (×2, 50 ms smoothing) and slightly tightens the loop.
- So walking or stepping movements sound like footsteps whose speed and pitch follow the body.

---

## 5. Design patterns worth keeping
1. **Orientation chooses and speed animates.** Where the limb points picks the note, region or position; how fast it moves controls loudness, density, loop length and how often notes can happen.
2. **Stillness = silence** (or a reverb tail). Sound exists only through movement, which fits the "equal weight to movement and sound" principle.
3. **Discrete notes come from passing through note zones**, not from strikes. Echome has no impact detection at all.
4. **Fix the weak spot when vertical:** heading is unreliable pointing up or down, so roll takes over the note and up/down shifts the octave.
5. **Choice of musical scale** keeps any movement musical. Scales include non-Western ones (iwato, niavent).
6. **Speed can choose the timbre** ("multi" instrument), which gives the overall energy of movement a character of its own.
7. **A backing drone or metronome** that the movement plays over.
8. **Everything is per user**, with colours, names and multiple sensors or phones at once; any input can be switched off.

## 6. Notes for our StickS3 build
- We can calculate the same four signals: tilt (pitch) and roll from gravity, speed from the gyro (cleaner than differencing angles). **Spin needs heading, which drifts without a magnetometer.** Options: reset it with KEY1, use the gyro's turning rate instead, or mostly use roll.
- Our mapping bench's tilt/zone modes are already close to Echome's midi mapping. The main differences: Echome triggers on change of note (not strikes) and uses speed to limit note rate and set loudness.
- Phones can be sensors too (Echome used OSC apps). In a browser, a phone's own motion sensors are available directly, so a phone could be a sensor with no extra app.
