# Six-string guitar sustainer — coil spec and wiring plan

Adaptation of a single-coil LM386 sustainer (LM386 module + coil on a steel screw + 2× 8×3 mm neodymium magnets, 5 V USB power, AUX input) into **six per-string driver coils mounted at the neck**.

- **Now:** Option B: single-channel, one LM386 drives all six coils.
- **Later:** Option C: hexaphonic, with each string's hex pickup channel driving its own coil through its own amp channel (e.g. 3× dual PAM8403 boards).

The coils are built once and work in both modes. Only the harness changes.

---

## 1. Why not the original coil spec

150 turns of 0.30 mm wire on a screw is about 2–3 m of wire at ~0.24 Ω/m, so each coil is **~0.5–1 Ω**. The LM386 is designed for 4–32 Ω loads. Into ~1 Ω it clips early and runs hot. The module's 220 µF output capacitor also forms a high-pass filter at ~700 Hz with a 1 Ω load, which cuts off the low E and A.

## 2. Coil spec (per coil, ×6)

| Item | Spec |
|---|---|
| Wire | **0.20 mm** enamelled copper (conductor diameter; ~0.22 mm overall) |
| Target resistance | **4.0 Ω**, measured while winding |
| Wire length | ~7 m (+ ~0.5 m leads) |
| Turns | ~400–450 on an M4 screw, ~15 mm winding length |
| Core | Plain steel screw (not stainless, which is often non-magnetic) |
| Magnets | 8×3 mm neodymium works. 6×3 mm gives more clearance at the neck (string spacing ~9 mm) |
| Orientation | Same magnet pole towards the strings on all six coils; all wound in the same direction |

Thicker wire gives more turns for the same resistance, so more ampere-turns and a stronger field. That is why 0.20 mm is used rather than thinner wire.

**Wire to buy:** 0.20 mm wire weighs ~0.29 g/m. Six coils plus leads come to ~45 m ≈ 13 g. A **50 g reel** (~170 m) covers a full rewind plus test coils; a 100 g reel suits more experimenting.

**Pre-wound alternatives:** no per-string driver coils were found for sale. Whole-guitar drivers (Sustainiac, Fernandes) exist but are single-channel only. A custom pickup winder could wind six bobbins to "4 Ω, 0.20 mm wire".

Fit a **2-pin connector (e.g. JST) on each coil** so the harness can be swapped between modes.

---

## 3. Option B: single-channel wiring (build now)

```
Bridge pickup -> buffer (op-amp/JFET) -> LM386 IN

LM386 OUT ---[phase DPDT]---+--- E6 -- A -- D ---+
                            |                    |
                            +--- G -- B -- E1 ---+---[phase DPDT]--- LM386 GND

Each group: 3 x 4 Ω in series = 12 Ω
Two groups in parallel        =  6 Ω total load
```

- **Per-string on/off:** a switch across each coil (shorting it removes that string; the rest of its group gets slightly more drive). For constant drive, use an SPDT that swaps the coil for a **3.9 Ω 2 W resistor**.
- **Phase switch:** a DPDT that reverses the leads to the whole coil network. In a feedback loop the polarity matters: one way sustains, the other damps the note or flips to a harmonic (like Fernandes' "harmonic" mode).
- **Output capacitor:** replace the module's 220 µF with **1000 µF 16 V** (cut-off ~27 Hz into 6 Ω; 220 µF would give ~120 Hz).
- **Input buffer:** the module's 10 kΩ input pot loads a passive pickup too heavily. Buffer it, or feed the module from a pedal or amp effects send.
- **Gain:** a sustainer loop needs plenty of gain. Use the module's high-gain setting if it has one; a compressor or AGC before the amp helps keep the loop stable.
- **Module ground pins:** both GND pins are the same connection.

### Power (Option B)
One LM386 draws ~150–300 mA. Any 5 V USB charger or power bank works.

---

## 4. Option C: hexaphonic wiring (later)

```
Hex pickup string n -> (buffer if needed) -> amp channel n -> coil n   (n = 1..6)
```

- 3× dual-channel class-D boards (e.g. PAM8403, ~3 W/ch into 4 Ω at 5 V) or 6× LM386 modules.
- PAM8403 outputs are **bridged (BTL)**: connect each coil across +OUT and −OUT, and never connect either side to ground. There's no output capacitor, so no bass loss.
- PAM8403 board pots are usually dual-gang (one pot for both channels), so add a separate trimmer on each input for per-string level.

### Power (Option C)
Six channels driven hard draw ~1–2.5 A in total.
- Use a **5 V 3 A USB-C charger or power bank**. A laptop USB port is not enough.
- Run power to each board on its own wires from one point (no daisy-chaining).
- Fit a **470–1000 µF** capacitor where the power comes in.
- Don't raise the voltage unless the coil load justifies it.

### Class-D "hash"
A class-D amp switches its output between 0 V and 5 V hundreds of thousands of times per second (PWM); the audio is the average. With a filterless chip the coil carries that full square wave right next to the pickups. The pickups and cable pick it up, and amp, pedal or interface inputs can turn it into audible fizz, whine or hiss.

To reduce it:
- ferrite beads plus small capacitors on each output (as the PAM8403 datasheet recommends)
- twisted coil leads
- amp boards mounted outside the guitar
- filtering on each board's 5 V supply

The LM386 doesn't switch, so it has none of this.

### Hex pickup candidates
- **Submarine SubSix (UK):** passive, analogue, six channels via two minijacks, ~2.4 kΩ per channel, ~£319.
- **Ubertar:** passive hex pickups with a breakout box giving six 1/4" outputs.
- Avoid the **Boss GK-5**, which is digital Serial GK only. The older analogue GK-3 is second-hand only.
- Mount the hex pickup at the bridge, away from the drivers.

---

## 5. Mounting (neck)

- Use the **bridge pickup only** while sustaining. The neck pickup will pick up the drivers and squeal.
- Keep the magnets **≥2–3 mm below the strings** to start. Neodymium pull on the strings can cause wolf tones or tuning wobble.
- With ~9 mm string spacing at the neck, adjacent magnets attract each other strongly, so mount them rigidly. Neighbouring strings get some crosstalk (irrelevant in Option B, a limit on separation in Option C).

## 6. Build checklist

- [ ] Buy 50 g reel of 0.20 mm enamelled copper, 6 steel screws, 6–12 magnets, JST 2-pin connectors
- [ ] Wind 6 coils to 4.0 Ω each; record measured values
- [ ] Replace LM386 module output cap with 1000 µF 16 V
- [ ] Build input buffer
- [ ] Wire 3+3 harness with per-string switches and phase DPDT
- [ ] Mount at neck, start with a generous gap, tune gain and phase

*Created 2026-12-19.*
