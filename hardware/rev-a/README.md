# Rev A board and enclosure: placement study

**Not for manufacture.** This checks that the Rev A parts physically fit
together. There is no schematic or routing yet, and several parts aren't
chosen. Live 3D model: https://claude.ai/artifact/3hHoKdxmkr6GLL7wT1nHj3
(private to its owner).

| | Small and thick | Slim and long |
|---|---|---|
| Outside size | 37.8 x 34.4 x 16.7 mm | 37.8 x 62.0 x 9.9 mm |
| Battery | Behind the board | Beside the board |
| Files | `enclosure/tinydap-compact.step` | `enclosure/tinydap-slim.step` |

Both use the same 32 x 30 x 0.8 mm board (`kicad/`), the same screen, the
same buttons and the same battery space (34 x 26 x 6.5 mm, the largest size
on a 602530T cell datasheet, 400 mAh minimum / 500 mAh nominal).

## What it found

- **The write-up's ~34 x 29 x 10 mm case (§26) can't hold the parts.** With
  the battery behind the board, the 5.05 mm headphone jack and 6.5 mm cell
  alone use 11.6 mm.
- **The board grew from 32 x 27 to 32 x 30 mm**, to leave room for the
  screen's flexible tail to fold round the top edge to the back.
- **An antenna is missing from the BOM.** ESP32-S3-PICO-1 has none built in.
  Space for a 3.2 x 1.6 mm chip antenna and a no-copper area are reserved,
  but it sits next to the battery and switches, so expect weak range.
- **The headphone jack's solder pads had to be trimmed** at the board edge.
- Parts limited by fit: five 4.6 mm pitch side switches fill the right edge.

## KiCad board

KiCad 10. `kicad-cli pcb drc`: 0 errors, 2 silkscreen warnings, 13
unconnected ground/VBUS items (nothing is routed). Limits set in the project
for typical fine-pitch fabrication: 0.1 mm clearance, 0.2 mm copper to edge.
Confirm them with the chosen board house.

Footprints in `TinyDAP.pretty` were drawn from datasheets, except:

| Footprint | Status |
|---|---|
| `LPS3015` | Placeholder pads. Copy Coilcraft's land pattern |
| `ESP32-S3-PICO-1` | From the package outline. Check Espressif's land pattern |
| `RESERVED_*` | Space only: 1.8 V regulator and level shifter not chosen |
| CS43131 | QFN-40 (CNZ) used, so either package fits. Check the ground pad size |

## Still open on the enclosure

- Nothing holds the two halves shut yet. Clips or screws follow once a shape
  is picked.
- No passives, battery connector or test pads are placed.
- Wall thickness is at least 0.5 mm by check. Compare that with the printing
  service's minimum for the chosen material.
