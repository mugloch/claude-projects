# Echome for browser

A new browser-based movement-to-sound project inspired by Maria Kapsali's Echome (University of Leeds, https://echome.leeds.ac.uk/), using an M5Stack StickS3 as the wearable sensor. It reuses Echome's mapping ideas rather than its sounds.

These are the project's research docs from the claude.ai Project "Echome for browser", plus the sensor firmware and tools. The web pages themselves are backed up in their own folders: `echome-piano-trigger/`, `echome-mapping-bench/`, `echome-style-modes/`.

## Docs
- `build-notes.md`: decisions, connection details (USB + Bluetooth), signals, and what each page does. **Start here.**
- `echome-mapping-reference.md`: how the newer Echome app (echome_pc) maps motion to sound, from its extracted Max patches.
- `max-patch-analysis.md`: the older studio patch (six sounds).
- `chrome-connect-analysis.md`: the original Chrome Web Bluetooth page and the original sensors' Bluetooth details.
- `echome-files-inventory.md`: what's in the Echome app folder, plus sample licensing.
- `echome-about.md`, `echome-site-pages.md`: the Echome website, summarised.
- `sensor-m5stack-sticks3.md`: StickS3 specs and connection options.

## Code
- `firmware/echome-sticks3-serial.ino`: StickS3 firmware. Streams accelerometer and gyro at about 100 Hz over USB serial and Bluetooth LE ("Echome StickS3"), and sends the KEY1/KEY2 button presses.
- `tools/extract-max-patches.py`: pulls the Max patches out of a Max collective (`.mxf`) without the audio.
