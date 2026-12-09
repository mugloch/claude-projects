# String ring generator

Python scripts that make 3D-printable STL rings that wedge between instrument strings.

- `ring.py`: a flat disc with a semicircular groove round its edge. Sizes are **A x B x C** (groove-bottom diameter x groove diameter x centre hole, 0 = solid).
- `bent_ring.py`: the same ring bent into an arch over a middle string, with its feet on the two outer strings. Sizes are **A x B x C x D** (D = clearance from the string line to the underside of the arch). `--supportless` shapes it to print without supports.

## Setup

    python3 -m pip install --user numpy fonttools

Keep `ring.py`, `bent_ring.py` and `DejaVuSans-Bold.ttf` in the same folder.

## Use

    python3 ring.py sizes.txt                # one "A x B x C" per line -> out/
    python3 bent_ring.py bent_sizes.txt      # one "A x B x C x D" per line -> out_bent/
    ... --plate                              # all rings in one STL

## Main options (both scripts)

| Option | Default | What it does |
|---|---|---|
| `--lip` | 0.5 | Lip above the groove (and below it, unless `--lip-bottom` is given) |
| `--lip-bottom` | same as `--lip` | Lip below the groove. Thin (e.g. 0.2) lets the ring sit low, e.g. near an electric guitar fretboard. The groove depth, which holds the string, is unchanged |
| `--groove-shallow` | 0 | Makes the groove slightly less than a semicircle (never deeper, so no undercut) |
| `--label none` | the number A | Turns off the engraving |
| `--plate`, `--bed`, `--gap` | off, 220x220 (bent), 200x200 (flat), 3 | Lay out all rings in one STL |

`lower-lip-section.png` compares the default lower lip with `--lip-bottom 0.2`.
