# Bowed string mapping

A physically modelled cello string (digital waveguide) played by movement, using only the Echome sensor's signals plus KEY1/KEY2. It can also run from a mouse mock or a StickS3.

- **Speed** bows the string. Stillness is silence; a fast rise gives an attack, a slow one a fade-in. Volume follows the speed average across a 30 dB dynamic range, and vibrato and bow pressure grow with the level.
- **Tilt** picks notes from a scale. Each note owns a band of tilt, so the pitch holds while you bow, and it only glides during deliberate travel.
- **Roll** moves the bow contact point: tone colour within ±0.3, harmonics towards the bridge, subharmonics towards the fingerboard.
- **Spin** sets the character, from sharp (attacks and stops follow speed closely) to continuous (long fades, silent only after a few seconds of stillness).
- **KEY1** resets the heading. **KEY2** holds the note.

Part of the Echome for browser project; see `echome-for-browser/build-notes.md` for the details. To use a sensor, open `index.html` from disk or a website in Chrome or Edge (the Claude preview blocks USB and Bluetooth).
