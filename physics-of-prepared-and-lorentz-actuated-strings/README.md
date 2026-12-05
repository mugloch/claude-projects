# The Physics of Prepared and Lorentz-Actuated Strings

Nov 2, 2026 · @Scott McLaughlin

A ring wedged between two strings is best described as **two strings coupled at a single point by a rigid mass**, not as a vibrating plane. Mass loading makes the overtones inharmonic, coupling splits modes into beating pairs, and wedging detunes the strings.

The ring also makes the string's two directions of vibration — its two **polarisations** — behave like two different instruments. This explains why rotating the actuating magnet 90° brings out different harmonics, and why up-bow and down-bow can produce different pitches.

## Why the ring doesn't make a vibrating plane

A vibrating plane, such as a membrane or plate, needs a continuous two-dimensional medium carrying stiffness or tension across its whole surface. Its modes have nodal *lines* and characteristic non-harmonic frequency ratios, such as a drumhead's 1 : 1.59 : 2.14.

With the ring, there is nothing between the strings to vibrate. The ring touches the strings at one place along their length, so the coupling happens at a point, not along the edges. Away from the ring, each string still behaves like an ordinary string.

A closer picture is a rope ladder with a single rung: two flexible lines joined at one spot by a rigid link. Some of its motions, especially twisting and rocking, have a slightly "planar" character, which may be what the plane intuition is picking up on.

## What the ring actually does

Six distinct effects combine to produce the sound.

1. **Mass loading makes the overtones inharmonic.** A heavy object clamped at one point divides each string into two coupled segments. The modes stop being whole-number multiples of the fundamental, giving a bell-like, slightly "out of tune with itself" quality — the same mechanism as John Cage's prepared-piano screws and bolts. Position matters: with the ring at 1/3 of the length, modes with a node there (3rd, 6th, 9th…) are barely affected, while the others shift.
2. **Coupling splits each mode into pairs.** Energy passes back and forth between the strings, so the system's modes combine both:
   - in-phase modes, where both strings move together and the ring translates as a whole
   - anti-phase modes, where the strings move oppositely and the ring rocks or twists

   The pairs differ slightly in frequency, producing beating and often a two-stage decay: a quick initial fade, then a long, quieter tail. It also means bowing or plucking one string makes the other sound.
3. **Polarisations get mixed.** A string vibrates both across the fingerboard and toward and away from it. The ring is rigid along the line joining the strings but free to rock perpendicular to it, so motion in one direction on one string converts into the other direction on the other string. This adds further beating and an evolving, "swirling" timbre.
4. **Static tension and detuning.** A wedged ring pushes the strings apart and raises their tension, sharpening them, possibly by different amounts.
5. **Contact nonlinearity.** The ring is held only by friction and pressure, so at larger amplitudes it can lose contact, slip, roll or chatter. This gives buzzing, noise bursts and timbres that change with dynamics: the same preparation sounds different at *pp* and *ff*.
6. **The ring's own resonances.** A metal ring has high, bell-like bending modes that can be excited, adding partials unrelated to the string pitches. A wooden ring is heavily damped, so this mostly disappears — one reason wood and metal rings sound so different, alongside their difference in mass.

## Polarisation and Lorentz-force actuation

Rotating the magnet 90° switches which polarisation of the string is driven and sensed. On a prepared string, the two polarisations have different frequencies and damping, so a different harmonic wins the feedback loop.

### The magnet doesn't pull the string

A static magnetic pull acting like a "negative spring" applies only to steel strings. The viola d'amore is strung with brass, which is essentially non-magnetic, so a magnet exerts no static force on it. Force exists only while the LTDM box passes current through the strings, where it interacts with the magnets as a Lorentz force. The magnet is therefore not a preparation; it only determines **which direction the string is pushed**.

### Why rotating the magnet changes the harmonics

The Lorentz force is perpendicular to both the current (along the string) and the magnetic field:

```latex
\mathbf{F} = I\,\mathbf{L} \times \mathbf{B}
```

A magnet below the string with its pole facing up pushes the string **side to side**. Turning it so the field runs across the string switches the force to **up and down**.

The feedback loop also *senses* only that polarisation. A string moving through the field generates a voltage only from motion in the direction the force acts. Whichever mode of that polarisation has the highest loop gain — strong coupling at the magnet and low damping — takes over and self-sustains.

The two polarisations differ in both respects:

- **Damping.** Side-to-side motion rocks the bridge and radiates efficiently through the body; up-and-down motion drives the bridge differently. A mode well damped in one direction may be lightly damped in the other, so a different mode wins.
- **Frequencies.** The coupling preparations leave the resonances largely inharmonic, and the ring is stiff in one direction but rocks in the other, so each polarisation has its own set of partials.

On a plain string the effect would be modest; the preparations magnify it. The article's observation that magnets near the midpoint let the fundamental dominate fits this model: coupling to each mode depends on that mode's shape at the magnet, and the midpoint is a node of every even mode.

### Bow-direction pitches

The bow drives the side-to-side polarisation, but its average sideways offset reverses with bow direction, and an asymmetric preparation responds differently to being pushed each way. A bowed inharmonic string also has more than one stable state, since there is no single harmonic series to lock onto. Near positions where two modes are equally excitable, the asymmetry decides which one locks in. A small shift is the same mode slightly retuned; a jump of about 3 semitones is a different mode taking over.

## Experiments to test both explanations

- [ ] **Slide the ring along the strings.** The coupled-mass model predicts a systematic change in timbre, with certain overtones reappearing at simple fractions of the length. A plane model predicts no such dependence.
- [ ] **Damp one string with a finger** while playing the other. If the sound becomes simpler and the beating stops, coupling was doing the work.
- [ ] **Compare playing soft and loud.** A large change in character points to contact nonlinearity.
- [ ] **Record a spectrogram** in Audacity or Sonic Visualiser. Look for paired, closely spaced partials beating against each other, and partials that don't line up with the harmonic series.
- [ ] **Map the two polarisations.** Without bowing, let the actuation drive the prepared string with the magnet in each orientation and record spectrograms. Compare them with up-bow and down-bow on the same string. If the bowed pitches match partials from one magnet orientation, the polarisation explanation is confirmed.
- [ ] **Move and rotate the magnets.** At each new position, record both orientations to map which modes each polarisation favours.

## Further reading and sources

- Marco Fusi and Scott McLaughlin, [Defamiliarisation of a string instrument through Lorentz-force actuation](https://echo.orpheusinstituut.be/article/defamiliarisation-of-a-string-instrument-through-lorentz-force-actuation), *ECHO* #8 (7 September 2026).
- Gabriel Weinreich, "Coupled piano strings", *Journal of the Acoustical Society of America* (1977) — beating and two-stage decay in coupled strings.
- Stefan Bilbao and colleagues' work on physical modelling of the prepared piano, treating preparations as masses and contact nonlinearities on strings.

The Weinreich and Bilbao references are from memory and not checked against sources.
