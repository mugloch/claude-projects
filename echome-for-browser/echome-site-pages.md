# Echome website: all other pages

Source: https://echome.leeds.ac.uk/ (University of Leeds). Summarised in my own words, Dec 2026. The About page is covered separately in `echome-about.md`.

Site map:
- Home: /
- About: /about-2/ (also /about/)
- Pedagogy: /pedagody/ (the URL is misspelt on the site)
- Kinesonic Embodiment: /studio-practice/
- Applications: /application/
- Performance and Installation: /performance-and-installation/
- How it works: /how-it-works/
- New(s)hoots: /232-2/
- echome at home: /echome-at-home/

---

## Home
Tagline: "Imagine you could make music out of your movement..." Shows a blue watercolour drawing by Ben Skinner.

## About (/about-2/) — what's extra beyond echome-about.md
- Echome describes itself in four ways at once: a wearable interface, a pedagogy, a creative medium for self-expression, and a research practice that maps sound-movement interaction and its social context.
- Technology: custom software running on off-the-shelf hardware, packaged as a secure, intuitive device.
- Influences, in addition to those already listed: experimental music, storytelling, philosophy of technology, creative health.
- Uses: dance training, healthy ageing, workshops, performance, installation. There are participant testimonies from the ART-thritis and Brand New Sense projects.
- There's a contact email for people who want to use echome in their own work.

## How it works  ← most relevant for the build
- **Sensors:** one or more motion sensors. The original version used Arduino Bluetooth microcontrollers measuring 3-axis acceleration, and/or an iPhone running a gyroscope app.
- **Case:** a custom wearable case holding the microcontroller, a rechargeable battery, and buttons for changing the sound. A harness lets it attach to any part of the body. (The site gives the size as "550mm x 550mm", which is almost certainly a typo, probably 55 mm.)
- **Software:** custom-built in **Max/MSP**. It runs on a Mac/PC laptop or on a dedicated "echome box".
- **Setup:** designed to be minimal, with no technical knowledge needed.
- **Not stated anywhere:** data format, sample rate, how movement is mapped to sound, the sound presets, the UI, or the communication protocol. Ask Maria or the team for the Max/MSP patch, which is the real spec.

## Pedagogy
- Pedagogy here means the principles, ethics and activities that guide how echome is used. It was developed alongside the hardware and software.
- **Guiding questions:** what activities and abilities echome makes possible; what good practice looks like; how to scaffold, start and end a session; what vocabulary is needed; how to move between the technology and lived experience; solo, partner and group work; and the limits of the practice.
- **Sources:** somatic practices (Feldenkrais, Skinner Releasing Technique), movement improvisation and composition, theatre devising, Pauline Oliveros's Deep Listening, accessibility thinking, digital performance scholarship.
- **Three ways in:**
  1. **Listening:** Deep Listening exercises, such as noticing what can be heard in different parts of the room, and the sounds objects make when tapped, dropped, pushed or lifted.
  2. **Movement:** build joy, trust and confidence in one's own movement. Start with present-moment body awareness and movement that feels possible and wanted. Use Laban's kinesphere to explore how body parts move in different directions. Then introduce sensors on different body parts.
  3. **Sensors:** how sensors are introduced really matters. They can be strapped on, held or carried. In a first group session, sit in a circle and pass one sensor around; the facilitator changes its sound with each pass or each full round. This lets people feel its shape and weight, and opt out at any time.

## Kinesonic Embodiment (studio practice)
- **Core idea:** sound-movement interaction can create a cross-sensory experience in which hearing becomes closely tied to the sense of movement. This is "kinesonic embodiment".
- A set of films was made with dance artists Sophie Alder and Sandrine Monin, plus Maria Kapsali, across four intensive workshops. They form a scaffold for building skills in working with echome.
- **Exercise sequence:**
  1. **Beginning I:** solo, one sound, one sensor. Shows the strategies people typically use the first time.
  2. **Beginning II:** solo, one textured sound. A triggering ("excitatory") gesture is developed into a "kinesonic thread": a movement phrase whose start sets off the sound and whose length matches the sound's length.
  3. **Progressing I (pairs):** one partner moves with a sensor, the other moves without. Builds listening and the habit of using sound to organise movement and interaction.
  4. **Progressing II (group):** everyone wears a sensor. Sound and movement form a shared "kinesonic web" that spreads across bodies. Non-sounding partners can also lead.
  5. **Dialogues, two or more sensors:** two sensors make two sounds at once, and the mover works them into one movement pattern.
  6. **Dialogues, meaning making:** the combination of movement, sensor position and sound produces imagery or associations that neither alone would.
  7. **Dialogues, alternating sounds:** a constraint where the sound must be activated through body parts other than the one wearing the sensor. This counters the sensor limb's tendency to lead.
  8. **Dialogues, pairs:** contact work with touch and weight-sharing, with sound as the medium of the relationship.

## Applications (six case studies)
- **Dance training:** Unbound Dance Theatre (founded by Sandrine Monin in 2024; echome is central to its work). Hunting Honey-Bee (six weeks in 2021, linked to Ability Northern Ballet).
- **Healthy ageing:** A Brand New Sense (ESRC Healthy Ageing Catalyst, 2023–24, working with care homes, charities and Leeds City Council; collaborators include Dr Antonis Stavropoulos-Kalinoglou and Rosemary Spencer). ART-thritis (five-week pilot in 2022, people living with arthritis and chronic pain expressing their experience).
- **Workshops:** Listening-Drawing (Leeds Central Library, Make Music Day, 21 June 2023, inspired by Kandinsky). Sonic Blankets (2021, with artist Sunny Vowles at Dai Hall, Huddersfield; Deep Listening plus echome used for composition).

## Performance and Installation
- **Inside Yellow Sound:** interactive installation for sighted, partially sighted and blind audiences, made with director Maria Oshodi and based on Kandinsky's *Yellow Sound* (1912).
- **Feathers:** dance theatre by Sandrine Monin with sighted and partially sighted performers. Part of her 2022–24 research on using echome to make dance accessible to blind and partially sighted people.
- **The Performance Ensemble:** a company of older performers directed by Alan Lyddiard. An ongoing collaboration.

## New(s)hoots (news, no dates given)
- **Age UK Leeds:** Sam Coates (Ways to Wellbeing Co-ordinator) uses echome in Moving with Confidence sessions and has developed her own format, starting with cardio to upbeat music.
- **Woven in Aire:** installation by final-year Theatre and Performance students, supervised by Prof George Rodosthenous.
- **Shifting Perspectives Symposium:** talk by Maria Kapsali on 26 April about Unbound Dance Theatre's two years of using echome.

## echome at home
- A participatory project with Age UK Leeds, funded by Research England and following on from Brand New Sense.
- Age UK Leeds received the software, sensors and **four echome boxes**. These are used at the Hub and lent to clients, volunteers and staff to take home.
- Five participants tested the box at home and helped write an accompanying booklet. A film documents the testing.
- **Findings with older adults:** self-determined movement supports engagement and self-efficacy; physical activity, sensory stimulation and mood are linked; sound helps people "take space" and connect with others.

---

## What this means for the browser version
- **The browser replaces both Max/MSP and the echome box.** The StickS3 replaces the Arduino sensor and case: its two buttons can do the case's "change sound" job, and it has a battery built in.
- **Multiple sensors:** the practice relies on two or more sensors per person (Dialogues) and on groups (kinesonic web). The app should support connecting several StickS3s at once, each with its own sound.
- **Facilitator controls:** the pass-the-sensor exercise needs a facilitator to switch a sensor's sound quickly, so this should be easy to do from both the screen and the device buttons.
- **Sound design:** the exercises call for texture-based sounds whose length can match a movement phrase (the kinesonic thread), and simple triggering gestures as well as continuous control.
- **Accessibility and older adults:** the main users include older adults and blind or partially sighted people. That means large, high-contrast UI, screen-reader support, minimal setup, and possibly a mode with no screen interaction (device buttons only).
- **At-home use:** the echome at home model suggests a simple "open the page, connect, play" flow, plus a printable guide like the booklet.
- **Biggest gap:** the actual movement-to-sound mappings and sound presets in the Max/MSP patch. Get these from the team.
