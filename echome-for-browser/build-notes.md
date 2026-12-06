# Echome for browser: build notes and decisions

## Project direction (Dec 2026)
- **A new project inspired by Echome, not a copy of it.** Echome's sounds and samples don't need to be reproduced. What matters is understanding **how Echome maps motion data to sound** (see `echome-mapping-reference.md`), so those mapping ideas can inform our own design and sounds.
- So the priority source material is the Max patches (mappings). The audio files and their licences are secondary.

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
- All pages include a mouse mock that produces realistic accelerometer and gyro data, so it goes through the same processing as the real sensor.

## Tools
- `extract-max-patches.py`: pulls the text patches out of a Max collective without the audio. Run on `echome_pc.mxf`: extracted all 10 patches.

## Testing status
- Pages are tested headlessly with the mouse mock and, for Bluetooth, a simulated sensor sending the 15-byte packets.
- Not yet tested with the real StickS3: the firmware (USB or Bluetooth), the button mapping (KEY1/KEY2 vs BtnA/BtnB), and how the axes feel when worn.
