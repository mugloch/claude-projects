# Brass harmonics: from string nodes to lip/air regime maps

Whiteboard made with Claude. Live version: https://claude.ai/artifact/43gEWDEQNb64ubRwM9bgq2

**On brass, the 'where' moves from the tube to pitch.**

## How the string picture maps to brass

| Strings (String Harmonics app) | Brass (proposed) |
| --- | --- |
| Nodes along the string | Resonance peaks along the pitch axis |
| Finger positions (ET pitch grid) | Valve combos or slide positions: one row of peaks each |
| Bow contact point picks the partial | Lip tuning (tension, aperture) picks the partial |
| Bow force | Air pressure (support) |
| Strong node masks a weak neighbour | Peaks a tone apart above partial 8 crowd each other |
| *No string equivalent* | New: up/down hysteresis, pedal tone, bell cutoff |

## Sketch: what lips and air can lock onto (open B♭ trumpet, schematic)

The board's interactive regime map is saved as [`regime-map.html`](regime-map.html); open it in a browser.

Companion app: [Brass Harmonics](https://claude.ai/artifact/AewED3Y1sfaMjaPnAUNP4D) (backed up in [`brass-harmonics/`](../brass-harmonics/)).

`board.json` holds the board's raw layout (every block, arrow and position), so it can be rebuilt later.
