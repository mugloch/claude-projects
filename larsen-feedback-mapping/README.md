# Larsen feedback mapping

The feedback model from the Larsen Hand Atlas (without the hand), played with the Echome sensor. The sensor is the microphone, moving around a speaker in a room of a set size and surfaces. What you hear is the room's own feedback (Larsen) tone.

- **Tilt** sets the distance from the speaker.
- **Spin** moves the mic round a circle that orbits the speaker.
- **Roll** sets the loop gain or adds a phase shift in the loop.
- **KEY1** switches roll between phase and gain. **KEY2** lets the other feedback tones into the sound.
- **Display:** a room map with the feedback field, a loop-gain spectrum, and a mock pad so you can try it without a sensor.

Part of the Echome for browser project; see `echome-for-browser/build-notes.md` for the details. To use a sensor, open `index.html` from disk or a website in Chrome or Edge (the Claude preview blocks USB and Bluetooth). Start with the volume low.
