# Echome Chrome "sensor connect" page (index.html + sketch3.js / sketch4.js)

Analysis of the original browser page (Dec 2026). Written by Kingsley Ash (2023). sketch4.js is the newer version: it fixes sensor numbers of 10 and above, and gives each sensor its own handlers. sketch3.js is the older version, with a bug where every sensor's data is labelled with whichever sensor connected last.

## What it does
- A **p5.js page** (p5.js v1.3.1 plus the **p5.ble** library) that connects to Echome sensors over **Web Bluetooth**, in Chrome only (other browsers are refused).
- It **doesn't make any sound.** It relays the sensor data to Max through **Xebra / MiraWeb**: a WebSocket to `localhost:8086` (Max's Mira web server), channel `fromBrowser`. Max's parent patch (not supplied) presumably passes this channel on to `s from_chrome`, which each `sensor_single_studio` copy listens to.
- On load it asks which sensor numbers to use (e.g. "1 2 3") and draws one "Connect to sensor N" button per sensor, each with a red/green connected square.
- When Max connects, it sends `sensor <index> <number>` for each sensor and `num_sensors <n>`.
- If Max isn't running, it shows an alert ("Please start echome software") and reloads.

## Bluetooth details (needed to talk to the original sensors)
- **Each sensor has its own service UUID, made from its number:** `19b100N0-e8f2-537e-4f6c-d104768a1214` (sensor 1 → `19b10010-…`, sensor 2 → `19b10020-…`). For 10 and above, `19b10NN0-…` (sketch4 only).
- **Characteristics** (the same for every sensor):
  - **pitch** `19b10011-e8f2-537e-4f6c-d104768a1214`
  - **roll** `19b10012-e8f2-537e-4f6c-d104768a1214`
  - **yaw** `19b10013-e8f2-537e-4f6c-d104768a1214`
  - An LED characteristic is referenced but its UUID is commented out (unused). A button characteristic is commented out too.
- **Data:** notifications, read by p5.ble as a single **unsigned byte (0–255)** per characteristic. The Max patch treats the values as **0–127** (`/63.5 − 1`), so the sensor presumably sends 0–127, MIDI-style. Older commented code sent these as MIDI CC 85/86/87.

## Messages sent to Max
- `<sensor# × 5> <pitch>`, `<sensor# × 5 + 1> <roll>`, `<sensor# × 5 + 2> <yaw>`, matching the Max patch's `route` on ids 5n, 5n+1, 5n+2.

## The key correction
**The sensor sends orientation angles (pitch, roll, yaw), worked out on the sensor itself, not raw acceleration.** So in the Max patch:
- **TILT = pitch angle**
- **ROLL = sin(π × roll)**, i.e. the sine of the roll angle if roll is scaled over ±180°: 0 when level or upside down, ±1 on its side
- **SPIN / "compass" = |yaw|**, a heading angle, which explains the name "compass"
- **SPEED = how fast the angles change**, roughly the speed of rotation

The original board was probably an Arduino Nano 33 BLE Sense. Its 9-axis IMU includes a **magnetometer**, which gives a yaw/compass heading that doesn't drift. **The StickS3 has no magnetometer**, so its yaw would drift. This is the main hardware difference to plan around (resetting yaw with KEY1, or replacing |yaw| with another signal).

## Still missing: please ask the team for
1. **The Arduino sensor firmware (most important):** how pitch/roll/yaw are calculated (filter, magnetometer or not), the angle ranges and how they're scaled to 0–127, the update rate, and what the LED and button do.
2. **The parent Max patch:** the Mira `fromBrowser` channel → `from_chrome`, the multi-sensor layout, the mixer/output and the `colours` coll.
3. **Sound parts:** `gong.maxpat`, `pfft-rain.maxpat`, `2d.wave-4x.wav`.
4. Anything on what the "echome box" runs (the same patch on a mini computer?).
