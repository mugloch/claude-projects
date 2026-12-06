# Echome: background (from echome.leeds.ac.uk/about)

Source: https://echome.leeds.ac.uk/about/ (University of Leeds). Summarised in my own words, Dec 2026.

## What it is
Echome is a wearable sound-and-movement interface together with a teaching practice built around it. It turns body movement into sound, and the practice explores "kinesonic embodiment": what it feels like to make sound with your body.

## Aims
- Build a new sensory experience that joins the sense of movement with hearing.
- Study how making sound-movement technology more widely available could open up new forms of expression and embodiment.
- Develop a vocabulary, a pedagogy and a critical framework for these experiences.

## Hardware (as described)
- A wristband with a small sensor unit worn on the wrist (shown in a photo as a black band with a red box).
- Movement produces sound in a way meant to be intuitive and accessible.
- The page gives no detail on sensor type, software, audio engine, connectivity or calibration.

## Guiding principles
1. Movement input and sound output get equal weight.
2. Ideas from different sound-movement practices are combined where they fit.
3. The user decides how they move.
4. Making sound from movement can be a way to explore self-formation.
5. Sound-movement interaction is a space for meeting others and building shared worlds.
6. The relationship with the technology should be playful and exploratory, open to chance and synchronicity.

## People
- Developers: Maria Kapsali, Kingsley Ash, Nikos Stavropoulos
- Dance artists: Sophie Alder, Sandrine Monin
- Also worked with industry professionals and a range of end-user groups
- Photography: Jules Lister

## Funding
- Cultural Institute Catalyst Award (2019–2021)
- Michael Beverley Innovation Fellowship (2020–2021)
- ESRC Healthy Ageing Catalyst Award (2022–2023)

## Research context
- Sound and movement shape each other, as in playing an acoustic instrument or exploring materials.
- Related products: MiMu Gloves (gesture-controlled music gloves), MusicGlove (certified hand-rehabilitation device), Motion Composer (whole-body system for people with different abilities).
- Digital interfaces separate sound from any physical instrument, so in principle any movement can be mapped to any sound.

## Other pages on the site
Home, About, Pedagogy, Kinesonic Embodiment, Applications, Performance and Installation, How it works, New(s)hoots, echome at home. The About page embeds a YouTube video (ID nB6FGTYWR70) with an audio track of a movement sonification.

## Implications for the browser version
- Core idea: map movement to sound, with equal care given to both sides.
- Possible browser inputs in place of the wrist sensor: phone motion sensors (DeviceMotion/DeviceOrientation API), webcam pose tracking, or mouse/touch gestures.
- Audio: Web Audio API.
- Design should follow the principles above: user-led movement, a playful feel, room for chance.
- Still to gather: the "How it works", "Pedagogy" and "echome at home" pages, which probably describe the actual mappings and user flow.
