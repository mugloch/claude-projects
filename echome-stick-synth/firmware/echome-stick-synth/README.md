# Echome stick synth (firmware for your own StickS3)

The stick plays the Echome-style "orientation plays a scale" mode by itself, through its built-in speaker. It reads its own motion, works out tilt, roll, spin and speed, picks notes the same way the Echome-style page does, and synthesises nine instruments plus "Multi". The control page (`echome-stick-synth-control.html`) connects over Bluetooth to change settings and watch, but makes no sound itself.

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
- **KEY2 (side button):** next instrument. **Hold KEY2:** sound off / on.
- Move to play: as on the Echome-style page, tilt picks the scale step, spin adds steps (roll adds them when pointing up or down), roll shifts the octave, and speed sets loudness and how quickly notes can follow each other. Still = silent.
- The screen shows the connection, instrument, last note and battery.

## Control page
Open `echome-stick-synth-control.html` in Chrome or Edge (from a file or an https website), press **Connect stick**, and choose "Echome Stick Synth". It shows the stick's current settings; changes apply at once. **Save settings on the stick** keeps them after power-off.

## Bluetooth format
Service `a3c87600-8ed3-4bdf-8a39-a01bebede295`
- `…7601` notify, 16 bytes LE: int16 tilt, roll, spin, speed (×10000); uint8 last note (MIDI), velocity (×127), note counter, instrument, battery %, audio load %, flags (1 sound off, 2 resting pose set, 4 pointing up/down, 8 roll adds steps), scale degree.
- `…7602` write: records of [id uint8][value float32 LE]. Ids 0–15 are settings (see `stick_core.h`); 200 KEY1, 201 KEY2, 202 sound off (1) / on (0), 203 save, 204 test note, 205 defaults.
- `…7603` read: all 16 settings as float32 LE.

## Notes
- Confirmed working on a StickS3 (Dec 2026) with esp32 3.3.13, board ESP32S3 Dev Module.
- Audio: 32 kHz mono, rendered in 8 ms blocks and queued on the speaker in 16 ms buffers.
- Keep the speaker level below about 75% when running on battery; louder can make the stick restart.
- The external DAC (PCM5102A on the Hat2 pins) is the next step once the board arrives.
