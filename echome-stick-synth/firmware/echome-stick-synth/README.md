# Echome stick synth (firmware for your own StickS3)

The stick plays the Echome-style "orientation plays a scale" mode by itself, through its built-in speaker, a PCM5102A DAC board on the Hat2 header (into any speaker with an aux input), or both. It reads its own motion, works out tilt, roll, spin and speed, picks notes the same way the Echome-style page does, and synthesises nine instruments plus "Multi". The control page (`echome-stick-synth-control.html`) connects over Bluetooth to change settings and watch, but makes no sound itself.

This is for your own stick. It replaces whatever firmware that stick has; it is not for Echome's sensors.

## Install
1. Install the Arduino IDE (2.x).
2. In Boards Manager, install **esp32** by Espressif **version 3.3.13** (the 3.3.x line). Version 4.0 rewrote the Bluetooth library and this sketch won't compile with it ("BLEDevice.h: No such file or directory"). Decline updates to 4.x for now.
3. In Library Manager, install or update **M5Unified** (it brings in M5GFX).
4. Open `echome-stick-synth.ino`. Keep `stick_core.h` in the same folder.
5. Choose the board **M5StickS3** if it's listed (under M5Stack boards); otherwise **ESP32S3 Dev Module** with *USB CDC On Boot: Enabled*, *Flash Size: 8MB*, *PSRAM: OPI PSRAM*.
6. Connect the stick by USB-C (a data cable). Hold the side reset button for about 2 s until the green LED blinks (download mode), choose the `/dev/cu.usbmodem…` port, and Upload. Then click the power button once to restart.

## Using it
- **KEY1 (front button):** the current pose becomes the resting pose (saved), and spin resets to 0.
- **Hold KEY1:** next output: speaker → DAC board → both (saved; shown at the bottom of the screen, red if the DAC output failed to start).
- **KEY2 (side button):** next instrument. **Hold KEY2:** sound off / on.
- Move to play: as on the Echome-style page, tilt picks the scale step, spin adds steps (roll adds them when pointing up or down), roll shifts the octave, and speed sets loudness and how quickly notes can follow each other. Still = silent.
- The screen shows the connection, instrument, last note and battery.

## DAC board (PCM5102A)
Wire it to the Hat2 header (check pin 1 against M5Stack's Hat2 diagram first):

| DAC pin | Stick Hat2 pin |
|---|---|
| VIN | 13 (3V3_L2) |
| GND | 1 (GND) |
| SCK | GND as well (the DAC makes its own clock) |
| BCK | 2 (G5) |
| LCK | 6 (G6) |
| DIN | 8 (G7) |

3V3_L2 is the rail that powers the stick's own processor, so it is on whenever the stick runs. The pads on the back of the DAC should read 1 L, 2 L, 3 H, 4 L (pad 3 = unmute). The DAC output is a second M5Unified speaker output on the I2S port the built-in speaker doesn't use; it sends mono (the same sound on left and right) at 32 kHz.

Start with the DAC level at 50% and the portable speaker's own volume low, then raise them. If it sounds distorted, lower the DAC level rather than the speaker. On a bigger speaker, octave 3 or 4 sounds fuller than the default 5.

**Detail:** "Auto" uses full detail (the piano's original 9 partials, the first 3 as detuned pairs, nothing cut above 7 kHz) whenever the DAC is in use, and the lighter version for the built-in speaker alone. Full detail costs about 1.5× as much processing for the piano; the other instruments are unchanged. Watch "audio load" on the control page.

## Control page
Open `echome-stick-synth-control.html` in Chrome or Edge (from a file or an https website), press **Connect stick**, and choose "Echome Stick Synth". It shows the stick's current settings; changes apply at once. **Save settings on the stick** keeps them after power-off.

## Bluetooth format
Service `a3c87600-8ed3-4bdf-8a39-a01bebede295`
- `…7601` notify, 16 bytes LE: int16 tilt, roll, spin, speed (×10000); uint8 last note (MIDI), velocity (×127), note counter, instrument, battery %, audio load %, flags (1 sound off, 2 resting pose set, 4 pointing up/down, 8 roll adds steps, 16 DAC output ready, 32 full detail), scale degree.
- `…7602` write: records of [id uint8][value float32 LE]. Ids 0–18 are settings (16 output 0 speaker / 1 DAC / 2 both, 17 DAC level, 18 detail 0 auto / 1 light / 2 full) (see `stick_core.h`); 200 KEY1, 201 KEY2, 202 sound off (1) / on (0), 203 save, 204 test note, 205 defaults.
- `…7603` read: all 19 settings as float32 LE (older firmware: 16).

## Notes
- Confirmed working on a StickS3 (Dec 2026) with esp32 3.3.13, board ESP32S3 Dev Module.
- Audio: 32 kHz mono, rendered in 8 ms blocks and queued on the speaker in 16 ms buffers.
- Keep the speaker level below about 75% when running on battery; louder can make the stick restart.
- Settings saved by the earlier 16-setting firmware still load; the new settings start at their defaults.
