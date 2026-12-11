# Echome for browser: build notes and decisions

## Project direction (Dec 2026)
- **A new project inspired by Echome, not a copy of it.** Echome's sounds and samples don't need to be reproduced. What matters is understanding **how Echome maps motion data to sound** (see `echome-mapping-reference.md`), so those mapping ideas can inform our own design and sounds.
- So the priority source material is the Max patches (mappings). The audio files and their licences are secondary.

## Hardware constraint (Dec 2026)
- **The sensor is an Echome sensor running Echome's own firmware, which must not be changed.** The browser pages connect using Echome's own Bluetooth formats.
- **The Echome sensor's firmware** (`echome_stick2.ino`, saved as `firmware/echome-stick2-original.ino`) runs on an M5Stack StickS3:
  - Device name "M5StickS3-IMU". The sensor number is set in the code (`DEVICE_NUM`, e.g. 24) and in the service UUID `19b10NN0-e8f2-537e-4f6c-d104768a1214` (sensor 24 → `19b10240-…`, sensor 7 → `19b10070-…`).
  - **One notify characteristic `7e400002-b5a3-f393-e0a9-e50e24dcca9e`**, a 23-byte packed little-endian packet: uint32 time (ms); int16 accel x, y, z (0.001 g); int16 gyro x, y, z (0.1 °/s); uint8 button A (1 while held); int16 roll, pitch, yaw (0.01°). The code's comment says 17 bytes, but the struct and its `static_assert` are 23.
  - Angles come from an on-sensor Madgwick filter (beta 0.1; no magnetometer, so yaw drifts). Roll and yaw are ±180°, pitch ±90°, which matches the ranges the pages had assumed. It sends one packet per IMU update while connected.
  - **Button A (front)** is sent as a held state. **Button B (side)** only turns the sensor's screen on and off and isn't sent. So there is one hardware button (used as KEY1); KEY2 stays on the keyboard and screen.
- **The pages support both formats.** The "Connect Echome sensor" option on the Echome-style, Bowed string and Larsen pages first looks for `7e400002-…`. If it's there, it uses the 23-byte packet: TILT = pitch/90, ROLL = sin(roll), SPIN = |yaw − offset|/180, and SPEED = gyro magnitude (°/s) ÷ "full at". Button A's press acts as KEY1. Otherwise it falls back to the older three one-byte characteristics `19b10011/12/13-…` (0–127; TILT = byte/63.5 − 1, angles quantised to about 3°, speed from angle changes). The sensor-number picker goes up to 40. Tested with simulated sensors in both formats (sensor 24: pitch 45°, roll 30°, yaw 90°, gyro 100 °/s → tilt 0.5, roll 0.5, spin 0.5; button A resets spin on the Echome-style and Bowed pages and switches roll mode on the Larsen page). Not yet tested with the real sensor.
- The custom firmware (`echome-sticks3-serial.ino`) and its USB/BLE format are only for a spare StickS3 with our own code, not for the Echome sensors.
- Pages that need raw acceleration for impact detection (piano trigger, mapping bench) don't connect to the Echome sensor yet, although the StickS3 Echome firmware does send raw acceleration and gyro.

## Decisions so far
- **KEY1 sets the resting position.** The pose held when KEY1 is pressed becomes the reference. It is saved in the browser and kept until KEY1 is pressed again. Mock and sensor have separate resting positions. On the computer keyboard, **1 = KEY1**. In the Echome-style page, KEY1 also **resets the heading** (spin) to 0.
- **KEY2 moves to the next mapping mode.** On the computer keyboard, **2 = KEY2**.
- **Connections:** both **USB serial** (Web Serial) and **Bluetooth LE** (Web Bluetooth), in Chrome or Edge. Bluetooth also works on Android Chrome; neither works in Safari/iOS. Neither works inside the Claude preview, so open the page from disk or from a website (Web Bluetooth needs HTTPS or a local file).

## Firmware (echome-sticks3-serial.ino)
Sends the same readings over USB and Bluetooth at the same time, about 100 Hz.
- **USB serial:** one line per reading, `ax,ay,az,gx,gy,gz` (accelerometer in g, gyroscope in °/s). Button presses come as separate lines: `key1`, `key2`.
- **Bluetooth LE:** device name **"Echome StickS3"**.
  - Service `a3c87500-8ed3-4bdf-8a39-a01bebede295`
  - Characteristic `a3c87501-8ed3-4bdf-8a39-a01bebede295` (notify), 15 bytes, little-endian: int16 ax, ay, az (milli-g); int16 gx, gy, gz (0.1 °/s); uint8 event (0 none, 1 KEY1, 2 KEY2); uint16 time in ms (wraps), used by the page to measure the time between readings.
  - It starts advertising again after a disconnect. The screen shows "BLE connected" / "BLE waiting".
  - These UUIDs are new and deliberately differ from the original Echome sensors' (`19b10010-…`).

## Signals (mapping bench)
- **Gravity direction:** a complementary filter (gyro keeps it in step during turns, the accelerometer corrects drift).
- **Tilt:** gravity direction relative to the resting position, shown as a 2D point on a pad. The pad can be rotated if "up" feels wrong for how the sensor is worn.
- **Linear acceleration / impact:** acceleration minus gravity. A strike is detected at the peak after it passes a threshold.
- **Movement energy:** smoothed maximum of linear acceleration and rotation speed. Rises quickly, falls slowly.
- **Turning:** rotation speed about the vertical axis.
- The sensor has no magnetometer, so compass heading drifts and position can't be tracked.

## Signals (Echome-style page)
- **Full orientation** from a Mahony filter (gyro integration plus accelerometer tilt correction).
- At KEY1 the page records which body axis is "up" and picks a "forward" axis: the first of x, y, z that isn't near "up", so the choice is stable.
- **TILT** = pitch of the forward axis ÷ 90°. **ROLL** = sin(roll about the forward axis). **SPIN** = |heading change since KEY1| ÷ 180°. **SPEED** = gyro magnitude ÷ "full at" setting (default 300 °/s), quick rise and short fall.
- Options: swap tilt/roll, invert tilt, invert roll, switch any signal off (it then reads 0, as in Echome).

## Pages
- `echome-piano-trigger.html`: first test (USB only). Acceleration distance from the centre → piano pitch (C4 to C5), played at the peak of a strike.
- `echome-mapping-bench.html` (USB + Bluetooth): five switchable mappings:
  1. Tilt picks the note, a strike plays it
  2. Tilt zones play bells (six zones, silent centre)
  3. Each strike plays the next note of an arpeggio
  4. Movement drives a synth drone (energy = volume/brightness, tilt = pitch/pan, turning = vibrato)
  5. Movement feeds a feedback loop (energy = feedback amount, tilt = howl pitch, turning = delay bend, strikes jolt it; has a limiter)
- `echome-style.html` (USB + Bluetooth; published as "Echome-style modes"): two modes that imitate Echome:
  - **Orientation plays a scale.** Tilt gives the scale step (±0.8 → 0…N). Spin adds 0…M steps, or roll adds them when vertical (|tilt| > 0.7) or when tilt is switched off. Roll sets the octave (−1…+1); when vertical, pointing up/down gives octave +1/−1. A note plays on note change, with a minimum gap of 300 ms × (1 − speed). Velocity 50–127 from speed; volume follows speed^0.6; reverb send falls with sudden speed changes. Echome's 6 scales, a key, a base octave and a sensitivity slider (N = 2 + s·10/12, M = s/2). Synthesised instruments in place of Echome's samples, plus "multi" (speed smoothed over 1 s picks the instrument). Drone and metronome as a backing, not movement-controlled.
  - **Scrub a recording.** The recording is split into three regions. Roll crossfades between them, spin sets the loop position within each, tilt sets playback speed 0.7–1.3× (with glide), speed shortens the loop (× 1→0.1) and sets volume (silent below 0.05, power 1.8 curve), and reverb comes in below a speed threshold. Built-in demo (rain | chords | bells) or the user's own file.
  - Differences from Echome: spin uses its full 0–1 range for adding notes (Echome only used the upper half); base octave 4 = C4; speed comes from the gyro rather than differences between angles.
- `bowed-string-mapping.html` (published as "Bowed string mapping"): the user's own mapping. It uses Echome sensor signals only (tilt, roll, spin, speed, KEY1, KEY2), with the mouse mock and StickS3 as other inputs.
  - **Sound:** a digital-waveguide bowed string (STK-style bow friction table), three string segments so a light "finger touch" can bring out harmonics, and bow pressure pulsed at f/2 or f/3 for subharmonics. Bow pressure follows the volume level (0.3 + 0.5·level^0.9) and never drops below the Schelleng minimum, which rises with bow speed and nearness to the bridge. It is capped for very slow bows to avoid crunch, except in the subharmonic zone. Bow weight slider adds or removes pressure. In this model loudness comes almost entirely from bow speed; pressure shapes the tone (thin or breaking up when too low, fuller as it rises, crunchy when too high). Body EQ and convolution reverb.
  - **Envelope (speed, with spin setting the character):** sound starts when speed passes the start threshold. Over a 100 ms decision window, a fast rise gives an attack and a slow rise gives a fade-in. Once playing, speed can drop below the threshold without stopping the sound. Volume follows a slow average of speed. KEY2 holds the note. Echome speed is measured over about 80 ms of angle history, because the angles arrive quantised to about 3°.
    - **Spin (smoothed, c = 0…1) sets how sharp or continuous the sound is.** Loudness follows speed at every setting (slightly smoother when sustained: rise 0.04→0.35 s, fall 0.08→0.5 s; speed average up to 0.6 s rise, 1 s fall). Full level needs only 60% of the speed at c = 1, so steady small movement builds it. What spin mainly changes is whether the sound can stop. At c = 0, attacks and sudden stops are sensitive and 0.25 s of stillness lets the sound go. At c = 1 there are no attacks (fade-ins only) and no sudden stops; low speed drops the level to a quiet floor (level 0.33 × c^1.5, about p; raised 6 dB from 0.22 after listening). After 1 s of complete stillness it fades to silence over about 4 s, and moving again during the fade brings it back ("back in"). In between, the attack threshold rises (×(1 + 6c), none above 0.8), and sudden stops are allowed only below c = 0.6 and get harder to trigger. If spin is switched off, a "Character when spin is off" slider sets c. The attack, stop and averaging sliders set the values at spin 0.
    - **Articulated notes at low spin** (strength 1 at c = 0, gone by c = 0.5). Crossing into a new tilt band while sounding re-bows with an attack (accent plus a brief damping of the string). Glissando is faded out (bend × (1 − strength)), and the pitch steps straight to the new note. If tilt is moving faster than the "Jump" setting (default 12 notes/s, measured over 50 ms), the note change waits until the movement slows, so a fast jump plays only where it lands and skips the notes in between. Tested: a slow climb of 3 notes at c = 0 gave 3 attacks and clean steps; a fast 6-note jump gave 1 attack and no intervening pitches; the same slow climb at c = 1 glided with no attacks.
    - Tested (high spin): small movement builds to about mp in 2 s, bigger movement reaches ff within about 1 s, and returning to small movement drops it within about 1.5 s. After a complete stop, fading starts after about 1 s and reaches silence about 4–5 s later.
    - Tested (simulated Echome sensor, abrupt start then stop): c = 0 gives attack + sudden stop; c = 0.5 gives fade-in + sudden stop; c = 1 gives fade-in, then a quiet floor and a fade after 1 s of stillness.
  - **Dynamics:** bow speed alone only spans a few dB in this model, so the level also sets an output gain over a "Dynamic range" setting (default 30 dB, pp to ff, curve (1 − level)^1.3), plus a lowpass that darkens soft playing (about 1.3 kHz at pp up to about 8 kHz at ff). Overall output 6 dB lower than before. Tested: 3° wiggles give p (−22 dB), 12° gives mf (−12 dB), 30° gives ff. The display shows the dynamic marking.
  - **Vibrato follows the level** (none below about 0.12, full at full level, curve^1.3), with depth set by "Vibrato at full level" (default ±0.35 semitones) and rate rising slightly with level (0.85–1.15 × the rate slider).
  - **Pitch (tilt):** a chosen scale and number of notes spread over tilt ±0.8, so each note owns a band of tilt. Inside its band the pitch stays on the note, so the hand can wobble while bowing. Pitch only bends towards the tilt position during deliberate travel: net movement over the last 0.5 s of at least 0.4 notes (full bend at 1.2), mostly in one direction. Back-and-forth bowing cancels out over the window. To change note, tilt must go 0.65 of a note past the current one (scaled by snap). A slew limit (glide) applies. Tested: a 2 Hz wobble of up to half a band gives no pitch change, even at a band edge.
  - **Bow contact point (roll):** within ±0.3 the bow moves between about 0.075 and 0.165 of the string length, which changes tone colour only. Beyond +0.3 the bow moves towards the bridge and a finger touch at node 2–5 (chosen as roll increases) brings out that harmonic, with growing strength and slight wandering. Beyond −0.3 the bow moves towards the fingerboard and the chance and depth of subharmonics (÷2 or ÷3) increase.
  - Opened from a local file in headless Chrome, the AudioWorklet engine fell back to ScriptProcessor. Both engines run the same DSP code.
- `larsen-feedback-mapping.html` (published as "Larsen feedback mapping"): the feedback model from the user's Larsen Hand Atlas (without the hand), played by the sensor. The sensor is the microphone and a speaker sits in a room of set size and surfaces. The sound is the room's own feedback tone, chosen with hysteresis, through the atlas's sine voices, soft saturation and compressor.
  - **Model:** open-loop transfer speaker → room → mic → amp across 30 Hz–2.5 kHz. It includes direct sound and image-source reflections (walls, plus floor and ceiling in 3D, to second order), room modes below about 450 Hz, diffuse reverberation above, speaker beaming and response, processing latency, and the mic pattern. The mic always faces the speaker. A peak in the in-phase gain Re(H) at or above 0 dB can sound. The current tone holds until a rival leads by the hysteresis amount (default 4 dB). Candidate odds come from a softmax with the "unpredictability" setting.
  - **Mapping:**
    - Tilt sets the distance from the speaker: tilt +0.8 → "tilt up" distance (default 0.2 m), −0.8 → "tilt down" distance (default 1.2 m).
    - Spin sets the position on a circle orbiting the speaker. Spin 0 is at "Spin 0 is at" (default the speaker's front), and spin 0→1 covers "travels" (default a full circle). Echome spin is |heading|, so turning either way goes the same way round.
    - Roll is selectable: loop gain (default, ± range 12 dB around "loop gain at roll 0"), a constant phase shift in the loop (± range up to 180°, rotating Re(H)), or nothing.
    - Where the orbit leaves the room, the mic slides along the wall.
    - Speed is shown but not used yet.
    - **No heading reset** here (the feedback pitch has no tonal frame); spin counts from where the sensor was at connection. **KEY1** switches roll between phase and loop gain. **KEY2** toggles "all candidates": every candidate tone with odds above 3% (and in-phase gain ≥ −6 dB) sounds, weighted by its odds, as in the atlas; off = only the hysteresis-held tone. Mute is an on-screen button only. Six sine voices.
  - **Display:**
    - Room map from above, with a precomputed feedback field at roll = 0 (colour = tone, repeating each octave; strength = how certain; grey = below unity). It also shows the orbit and the near/far rings, the speaker (drag it to move it), and the mic with a 6 s trail coloured by the sounding tone, plus start, jump and stop marks.
    - Loop gain spectrum with the 0 dB line.
    - Readout: note, Hz, margin, rival, distance, angle, gain or phase, and odds.
    - A mock pad (up/down = tilt, left/right = roll; scroll = spin).
  - **Room controls:** length, width, ceiling height, surfaces (presets and absorption, giving RT60), mode strength, mic and speaker heights, speaker facing, cheap 2D mode. **Feedback controls:** mic pattern, latency, hysteresis, unpredictability.
  - **Tested** (mock): tilt and spin place the mic as expected; the feedback map is ready about 3 s after load. Roll as gain: −1 and −0.5 give silence, 0 and above sound (188 Hz at that spot). Roll as phase: −1 → 133 Hz, −0.5 → 158, 0 → 189, +0.5 → 420, +1 → 434.
- All pages include a mouse mock that produces realistic accelerometer and gyro data, so it goes through the same processing as the real sensor.
- Mock scroll (spin) moves in proportion to the scroll distance, so MacBook trackpads work (before, every event jumped 17°). The Bowed string page has a scroll sensitivity slider (saved as `echome.scrollSens`, shared when pages share an origin). On the Bowed string and Echome-style pages, mock spin pins at 0 and 1 instead of folding back.

## Stick synth (your own StickS3, Dec 2026)
- **Idea:** the stick does everything (motion → signals → mapping → synth → sound); the laptop page only edits settings and monitors. The delay is a few ms and it keeps playing if Bluetooth drops. Streaming control values from the laptop was rejected (double Bluetooth delay, stutters with the link).
- **First build: `echome-stick-synth` firmware** (Arduino, M5Unified) + `stick_core.h` (platform-free C++, tested on a computer) + `echome-stick-synth-control.html` (published as "Echome stick synth control").
  - Ports the Echome-style page's "orientation plays a scale" mode exactly: Mahony orientation, rest frame from KEY1 (saved in NVS), signals, Echome's note logic (tilt step, spin/roll adds, octave from roll or vertical, min gap 300 ms × (1 − speed), velocity 50–127, volume follows speed^0.6, reverb send from speed steadiness), "multi" by smoothed speed.
  - Instruments ported from the page: piano, xylophone, celesta, marimba, cello, harp, guitar, accordion, percussion (additive partials, polyBLEP saw/square with SVF lowpass, plucks, pitch-drop drum, noise clicks); 8 voices; Schroeder reverb; soft limiter. 32 kHz mono, 256-sample blocks, played on the built-in speaker with `M5.Speaker.playRaw` in 512-sample chunks (3 rotating buffers, queue depth 2). Audio task on core 1, priority 5; control at 100 Hz in `loop()`; notes passed through a lock-free queue.
  - Buttons: KEY1 = resting pose and heading reset; KEY2 = next instrument; hold KEY2 = sound off/on. Default octave 5 (the small speaker has little below ~300 Hz).
  - Bluetooth: service `a3c87600-…`; `…7601` notify 16-byte status; `…7602` write [id u8][float32] records (16 settings, commands 200–205); `…7603` read all settings.
  - Tested: on a computer, every instrument renders without NaNs at the right pitch; the scale mode plays the expected notes and is silent when still; tipping 45° gives tilt 0.5; render cost 12 µs per 8 ms block on the test computer. The firmware compiled against stand-in headers only; not yet run on a stick (the speaker streaming, buttons and BLE calls are unverified). The page was tested against a simulated stick.
  - **Runs on a real StickS3 (11 Dec 2026).** Build needs **esp32 by Espressif 3.3.13**: version 4.0.0 (19 Nov 2026) rewrote the BLE library (global `BLE` object, `#include <BLE.h>`; no `BLEDevice.h`), so the sketch failed with "BLEDevice.h: No such file or directory". The Bluetooth includes now come first in the sketch. Upload: hold the side reset button ~2 s until the green LED blinks (download mode), port `/dev/cu.usbmodem…`.
  - On the stick the piano showed a high audio load (other instruments were fine). Optimised partial instruments: envelopes computed every 16 samples with linear ramps, integer phase with an 8192-point sine table, partials above 7 kHz dropped, partials below about −70 dB skipped (voice ends when all are silent), piano with 8 partials and only the fundamental doubled. Fast-playing test (a note every 32 ms, 8 voices): piano 117 → 49 µs per block, xylophone/celesta/marimba about 29 → 13 µs on the test computer.
  - DAC board output (11 Dec 2026): PCM5102A on Hat2 G5 (BCK), G6 (LCK), G7 (DIN), VIN on 3V3_L2 (the rail that powers the ESP32-S3, always on while running), SCK to GND. Implemented as a second `m5::Speaker_Class` on the I2S port the built-in speaker doesn't use (M5Unified uses the new `i2s_std` driver on IDF 5, so the two don't conflict); mono at 32 kHz. New settings 16 output (speaker / DAC / both), 17 DAC level, 18 detail (auto / light / full); telemetry flags 16 DAC ready, 32 full detail. Hold KEY1 cycles the output. Saved settings from the 16-setting version still load.
  - Detail: "full" restores the original piano (9 partials, first 3 as detuned pairs, no 7 kHz cap) for bigger speakers, keeping the speed-ups that don't change the sound. Auto = full when the DAC is in use. Fast-playing test: piano light 42–46 µs, full 55–77 µs per block (original 117). Not yet tested on the stick: DAC output itself and the DAC level scaling (M5Unified's gain curve unconfirmed).
  - Next: external PCM5102A DAC on Hat2 pins (G5/G6/G7, 3V3, GND) when the board arrives; later, port to the esp32 4.x BLE API once it settles.

## Tools
- `extract-max-patches.py`: pulls the text patches out of a Max collective without the audio. Run on `echome_pc.mxf`: extracted all 10 patches.

## Testing status
- Pages are tested headlessly with the mouse mock and, for Bluetooth, a simulated sensor sending the 15-byte packets.
- Not yet tested with the real StickS3: the firmware (USB or Bluetooth), the button mapping (KEY1/KEY2 vs BtnA/BtnB), and how the axes feel when worn.
