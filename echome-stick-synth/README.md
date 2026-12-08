# Echome stick synth

Your own StickS3 plays the Echome-style "orientation plays a scale" mode by itself, through its built-in speaker. This browser page connects over Bluetooth to change the stick's settings and to watch what it's doing; the page makes no sound.

- `index.html`: the control page ("Echome stick synth control"). Open it in Chrome or Edge, from a file or an https website.
- `firmware/echome-stick-synth/`: the Arduino sketch. `stick_core.h` holds the motion, note logic and synth as platform-free C++. See the README there for install steps and the Bluetooth format.
- `test/test_core.cpp`: renders the synth on a computer and checks it (`g++ -O2 -std=c++17 test_core.cpp`).

This is for your own stick, not Echome's sensors. It has been tested on a computer and against a simulated stick, but not yet on hardware. Part of the Echome for browser project; see `echome-for-browser/build-notes.md`.
