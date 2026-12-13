# DAC board soldering and wiring

A spreadsheet (Claude Sheets) for soldering the I2S DAC board and wiring it to the StickS3 for the [Echome stick synth](../echome-stick-synth/).

Live version: https://claude.ai/artifact/W4BEsD1BJDLjL76CPuPmZW

Each tab is also saved as a CSV file (`wiring.csv`, `steps.csv`, `parts.csv`); `workbook.json` holds all three with the dropdown and checkbox columns.

## Wiring

| DAC pin | Goes to | How | Why | Checked |
| --- | --- | --- | --- | --- |
| VCC | Stick Hat2 pin 3 (EXT_5V) | Wire to stick | Power. Tick "5 V out on Hat2 pin 3" on the control page first; then power the stick only through USB-C | ☐ |
| 3.3V | XMT | Wire on board | The board's own 3.3 V, for XMT only. Nothing feeds power in here | ☐ |
| GND | Stick Hat2 pin 1 (GND) | Wire to stick | The one ground wire. Also joined to FLT, DMP and SCL on the board | ☐ |
| FLT | GND | Solder bridge | Normal filter | ☐ |
| DMP | GND | Solder bridge | De-emphasis off | ☐ |
| SCL | GND | Solder bridge | DAC makes its own clock. Keep solder off BCK, right next to it | ☐ |
| BCK | Stick Hat2 pin 2 (G5) | Wire to stick | Bit clock | ☐ |
| DIN | Stick Hat2 pin 8 (G7) | Wire to stick | Audio data | ☐ |
| LCK | Stick Hat2 pin 6 (G6) | Wire to stick | Left/right clock | ☐ |
| FMT | GND | Wire on board | Standard (I2S) format | ☐ |
| XMT | 3.3V | Wire on board | Unmute | ☐ |

## Steps

| # | Step | Detail | Done |
| --- | --- | --- | --- |
| 1 | Set up the iron | Adjustable iron at 330–350 °C. Clean the tip on a damp sponge or brass wool. Work somewhere ventilated | ☐ |
| 2 | Hold the pins straight | Long ends of the pin strip into the breadboard, DAC board sitting on the short ends, labels up | ☐ |
| 3 | Solder each pin | Touch the iron to the pin and pad together for about 1 s, feed solder into the joint (not onto the iron), take the solder away, then the iron. 2–3 s per joint | ☐ |
| 4 | Inspect the joints | Each should be a small shiny cone hugging the pin. Reheat any ball on top or dull, grainy blob | ☐ |
| 5 | Bridge GND, FLT, DMP, SCL | One blob running along the four joints, or a short piece of bare wire soldered across them | ☐ |
| 6 | Check the SCL–BCK gap | Use a magnifier or phone camera: no solder may join SCL to BCK, or the clock is shorted to ground | ☐ |
| 7 | Wire FMT to GND | Short insulated wire on the board | ☐ |
| 8 | Wire XMT to 3.3V | Short insulated wire on the board | ☐ |
| 9 | Connect the five jumpers | Male end into the stick, female end onto the DAC pin: VCC, GND, BCK, LCK, DIN (see Wiring) | ☐ |
| 10 | Turn on 5 V out | Control page opened from the downloaded file (not inside Claude): tick 5 V out, press Save settings on the stick. Power only through USB-C | ☐ |
| 11 | Run the tone test | Upload dac-tone-test. Expect a steady tone, a steady red light on the board, and no brownout message in the Serial Monitor | ☐ |
| 12 | Back to the synth | Upload the synth firmware again and set Output to DAC or Both on the control page | ☐ |

## Parts

| Item | Spec | Used for | Have it |
| --- | --- | --- | --- |
| Soldering iron | Adjustable temperature, set to 330–350 °C | All joints | ☐ |
| Solder | Rosin-core, 0.6–0.8 mm | All joints | ☐ |
| Tip cleaner | Damp sponge or brass wool | Keeping the tip clean | ☐ |
| Thin wire | Solid core, 24–26 AWG, a few cm | Bridges and the FMT and XMT links | ☐ |
| Cutters and wire stripper |  | Preparing wire | ☐ |
| Male-to-female jumper wires (Dupont) | 5 | DAC to stick: male end into the stick, female onto the DAC | ☐ |
| Flux pen | Optional | Easier joints | ☐ |
| Helping hands stand | Optional | Holding the board | ☐ |
| Magnifier or phone camera |  | Checking for unwanted bridges, especially SCL–BCK | ☐ |
