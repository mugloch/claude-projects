# Echome Max patch: what it does (sensor_single_studio.maxpat)

Analysis of the Max 8 patch for one sensor (Dec 2026). **Updated after reading the Chrome page (see `chrome-connect-analysis.md`): the three inputs are pitch, roll and yaw orientation angles, not raw accelerometer axes.** For the newer echome_pc app, see `echome-mapping-reference.md`.

The patch takes one argument, `#1` = sensor number, so a parent patch loads one copy per sensor. Each copy shows a user name, a colour (from `coll colours`) and a "Connected" light, and has sliders for six sounds. Each copy sends its audio to `send~ left` / `send~ right`, mono to both.

Parts not included in the file, which would need recreating or getting from the team: `gong.maxpat` (the metalwood voice), `pfft-rain.maxpat` (the genclick spectral patch), `2d.wave-4x.wav` (the 30-second sound file for 3Dwave), and `yafr2` (a reverb from Max's examples). The parent patch is missing too, including whatever feeds `r from_chrome` from the Mira `fromBrowser` channel.

---

## 1. Input: where the data comes from (`p sensor_connect`)

- **The data arrives from the Chrome page** (Web Bluetooth via p5.ble, relayed to Max over Xebra/MiraWeb), received here as `r from_chrome`.
- **Message format:** `<id> <value>`. Each sensor gets a block of 5 ids starting at `sensor# × 5`:
  - `5n + 0` = **pitch**, `5n + 1` = **roll**, `5n + 2` = **yaw**: orientation angles worked out on the sensor
  - `5n + 3`, `5n + 4` were probably proximity and gesture, from an older version (an unconnected `route accelx accely accelz proximity gesture` is left over, which suggests an Arduino Nano 33 BLE Sense). **Nothing uses them now.**
- **Values are 0–127** (7-bit), converted to −1…+1 with `/63.5 − 1`. The angle ranges behind them are in the sensor firmware (not supplied).
- No gyroscope data, gravity removal or resting-position calibration happens in Max: whatever orientation the sensor computes is used directly.
- **Smoothing:** each signal goes through a 10 ms `line`.

## 2. The four control signals

| Shown as | Sent as | How it's computed | Range |
|---|---|---|---|
| **TILT** | `#1pitch` | pitch angle | −1…+1 |
| **ROLL** | `#1roll` | sin(π × roll): if roll covers ±180°, this is sin(roll angle), so 0 when level or upside down and ±1 on its side | −1…+1 |
| **SPIN** | `#1compass` | \|yaw\|: how far the heading is from the reference direction (hence "compass") | 0…1 |
| **SPEED** | `#1speed` | largest sample-to-sample change across the three smoothed signals (pitch weighted double), ×2, clipped 0–1, then `slide 2 5` (quick rise, short fall), i.e. roughly how fast the sensor is rotating | 0…1 |

Also:
- **Connected:** every second the patch checks whether a new pitch value has arrived. If not, it marks the sensor disconnected and mutes everything (`mute~`, plus a 100 ms fade inside each sound).
- An extra output (the change in a 10-sample running average of yaw) is computed but not used.

## 3. The six sounds

Each has its own volume slider (`gain~`), so choosing or mixing sounds is done with the sliders, probably via Mira on an iPad (there's a `mira.frame`).

### purebeat: beating sine drone (always on while connected)
- Five harmonics of C2 (65.4 Hz): f, 2f, 3f, 4f, 5f.
- Each harmonic is a **pair of sine waves slightly out of tune**, so they "beat" (pulse):
  - one is offset by 7 × (1 − |TILT|) Hz
  - the other by 7 × ROLL Hz
  - beat rate = 7 × |(1 − |TILT|) − ROLL| Hz, so roughly 7 Hz at rest
- **SPIN (heading) crossfades between the five harmonics** (0–0.25: 1st→2nd, 0.25–0.5: 2nd→3rd, and so on), so turning to face different directions picks the register.
- SPEED isn't used: it's a constant drone shaped by orientation.

### resosweep: resonant filtered drone (sounds only when moving)
- Two triangle waves at about C2 (65.4 + 5 × TILT Hz, so TILT bends the pitch slightly) and its octave.
- Bandpass filter (`svf~`):
  - **SPIN sweeps the filter** from MIDI 40 to 80 (about 82–830 Hz)
  - **|ROLL| sets the resonance** (Q 0.5–0.95)
- **SPEED = volume**, rising almost instantly and fading over about 1000 samples, so it's silent when still.

### metalwood: struck gong notes (discrete)
- **Triggers are zero-crossings:** a note plays each time TILT or ROLL crosses 0, i.e. when the sensor tips through level on that axis.
  - TILT going above 0 → base 36 (C2); TILT going below 0 → 48 (C3)
  - ROLL going above 0 → 60 (C4); ROLL going below 0 → 72 (C5)
- **SPIN (heading) picks the note within the octave from 10 zones:** round(SPIN × 10) → offsets 12, 8, 3, 10, 5, 0, 7, 2, 9, 4 (zones 5–9 climb in fifths: 0, 7, 2, 9, 4). So these are compass-direction zones, not tilt zones.
- Voice: `poly~ gong 32` (32-voice gong, patch not included).
- SPEED is scaled to 0–127, apparently meant for loudness, but isn't connected, so every note is the same volume.

### genclick: spectral "rain" clicks (sounds when moving)
- Noise goes through a spectral (FFT) patch (`pfft-rain`, not included) shaped by a 256-point buffer `raincloud`, presumably one gain per frequency band. Then reverb.
- While SPEED > 0.1, a timer **lights up random frequency bands**:
  - how often: SPIN × 200 ms between droplets
  - which band: |TILT| × 128 + random(|ROLL| × 256), so TILT sets the frequency region and ROLL the random spread
- A second timer fades all bands by 0.95 per tick. Its interval comes from SPEED: fast movement means slow fading (droplets ring on); stillness means very fast fading (silence).

### 3Dwave: scanned sound file (sounds when moving)
- Plays a 30-second file as a 4-row wavetable (`2d.wave~`): each row (7.5 s) plays at about normal speed (phasor 0.133 Hz).
- **TILT sets how fast it morphs between the 4 rows** (0.1–20 Hz).
- Resonant lowpass (`lores~`):
  - **ROLL sets the cutoff** (MIDI 10–80, about 13–830 Hz)
  - **resonance = 1 − SPEED**, so it gets more resonant as movement slows
- **On/off from SPEED > 0.1**, with a smooth fade. Peak limiter.

### mchammer: shimmering cloud of pulse waves (sounds when moving)
- 56 pulse-wave voices (`mc.rect~`), each through its own bandpass filter.
- **Re-tuning events come at a rate set by ROLL** (phasor at ROLL × 5 Hz, up to 5 per second). Each event:
  - picks a new random note from a pentatonic-style set
  - gives it to a random voice
  - glides there over SPIN × 100 ms
- Every 32 events the base note jumps somewhere random between MIDI 36 and 83.
- **|TILT| sets the filter centre** (around |TILT| × 100 Hz, spread across the voices), i.e. brightness.
- **SPEED = volume**, with a very slow release (`slide 10 8000`).

---

## 4. What this means for the browser version

- **The original already ran through Chrome** (Web Bluetooth), so a browser version fits the system's existing design. The browser version would also replace Max for sound, so Max, Mira and Xebra are no longer needed.
- **The four signals are orientation-based:** TILT = pitch, ROLL = sin(roll), SPIN = |yaw| (heading), SPEED = rate of change. The StickS3 can calculate pitch and roll reliably. **Its yaw will drift because it has no magnetometer**, so SPIN needs a plan: reset yaw with KEY1, accept slow drift, or substitute another signal.
- **Discrete triggers** in the original are zero-crossings of TILT/ROLL, with SPIN (heading) choosing among 10 note zones (metalwood). Every other sound is continuous and mostly gated by SPEED.
- **Hardest to recreate:** the gong voice, the pfft-rain patch and the 3Dwave sound file, because they aren't in this file. purebeat, resosweep and mchammer are all straightforward in Web Audio.
- **To ask Maria's team for:** the Arduino sensor firmware (angle ranges, scaling, filter, update rate), gong.maxpat, pfft-rain.maxpat, 2d.wave-4x.wav and the parent patch.
