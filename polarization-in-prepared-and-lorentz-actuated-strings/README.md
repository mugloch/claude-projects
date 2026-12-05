# Polarization in Prepared and Lorentz-Actuated Strings

Nov 2, 2026 · @Scott McLaughlin

Rotating the magnet 90° switches which polarization of the string is driven and sensed. On a prepared string, the two polarizations have different frequencies and damping, so a different harmonic wins the feedback loop. The same two-polarization mechanism likely explains why up-bow and down-bow can produce different pitches.

## The magnet doesn't pull the string

A static magnetic pull acting like a "negative spring" applies only to steel strings. The viola d'amore is strung with brass, which is essentially non-magnetic, so a magnet exerts no static force on it. Force exists only while the LTDM box passes current through the strings, where it interacts with the magnets as a Lorentz force.

The magnet is therefore not a preparation. It only determines **which direction the string is pushed**.

## Why rotating the magnet changes the harmonics

The Lorentz force is perpendicular to both the current (along the string) and the magnetic field:

```latex
\mathbf{F} = I\,\mathbf{L} \times \mathbf{B}
```

This is counterintuitive: a magnet below the string with its pole facing up pushes the string **side to side**. Turning it so the field runs across the string switches the force to **up and down**. Rotating the magnet 90° switches the driven polarization.

The feedback loop also *senses* only that polarization. A string moving through the field generates a voltage only from motion in the direction the force acts. Whichever mode of that polarization has the highest loop gain — strong coupling at the magnet and low damping — takes over and self-sustains.

The two polarizations differ in both respects:

- **Damping.** Side-to-side motion rocks the bridge and radiates efficiently through the body; up-and-down motion drives the bridge differently. A mode well damped in one direction may be lightly damped in the other, so a different mode wins.
- **Frequencies.** The coupling preparations leave the resonances largely inharmonic, and the ring is stiff in one direction but rocks in the other, so each polarization has its own set of partials.

On a plain string the effect would be modest; the preparations magnify it.

The article's observation that magnets near the midpoint let the fundamental dominate fits this model. Coupling to each mode depends on that mode's shape at the magnet, and the midpoint is a node of every even mode. Moving the magnets, and rotating them at each position, would map the two polarization sets separately.

## Bow-direction pitches

The Lorentz setup shows directly that the two polarizations of a prepared string behave like different instruments. The bow drives one polarization, but its average sideways offset reverses with bow direction, and an asymmetric preparation responds differently to being pushed each way. Near positions where two modes are equally excitable, this decides which one locks in — explaining occasional jumps of about 3 semitones rather than a small detuning.

- [ ] **Test:** without bowing, let the actuation drive the prepared string with the magnet in each orientation and record spectrograms. Compare them with up-bow and down-bow on the same string. If the bowed pitches match partials from one magnet orientation, the polarization explanation is confirmed.

## Sources

- Marco Fusi and Scott McLaughlin, [Defamiliarisation of a string instrument through Lorentz-force actuation](https://echo.orpheusinstituut.be/article/defamiliarisation-of-a-string-instrument-through-lorentz-force-actuation), *ECHO* #8 (7 September 2026).
