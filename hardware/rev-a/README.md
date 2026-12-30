# Rev A board and enclosure: placement study

**Not for manufacture.** This checks that the Rev A parts physically fit
together. There is no schematic or routing yet, and several parts aren't
chosen. Live 3D model: https://claude.ai/artifact/3hHoKdxmkr6GLL7wT1nHj3

![Case with rulers, in millimetres](enclosure/tinydap.png)

| | Now (v2) | First thick version (v1) |
|---|---|---|
| Case | 36.8 x 30.6 x 17.3 mm | 37.8 x 34.4 x 16.7 mm |
| Outer volume (W x D x H) | 19.5 cm3 | 21.7 cm3 |
| Board | 32.45 x 27 x 0.8 mm | 32 x 30 x 0.8 mm |
| Buttons | 3 right, 2 left | 5 right |

A slim 37.8 x 62 x 9.9 mm version was also modelled and not chosen (commit
`70dab85`). Case size excludes the buttons and the card's edge.

## What sets the size

The battery and headphone jack do, not the chips. The battery space is
34 x 26 x 6.5 mm, the largest size on a 602530T cell datasheet (400 mAh
minimum / 500 mAh nominal). The case is within about 3 mm of it in width and
5 mm in depth. Going much smaller needs a smaller battery.

v2 gets smaller by putting the jack under the screen instead of beside it.
That makes it 0.6 mm thicker.

## Layout and noise

- The buck-boost regulator (U4) is near the bottom edge, about 17 mm centre to
  centre from the DAC (U2) at the top. In v1 it was right beside the DAC.
- The ESP32 sits between the card socket and the DAC, so the SD lines can stay
  short and avoid the DAC.
- When routing: keep layer 2 an unbroken ground plane.

This is good practice, not proof. Noise can only be judged by measuring a
real board (Stage 2 and Stage 3).

## Other findings

- **The write-up's ~34 x 29 x 10 mm case (section 26) can't hold the parts.**
- **An antenna is missing from the BOM.** ESP32-S3-PICO-1 has none built in.
  Space is reserved, but it is beside the DAC and above the battery. Expect
  weak range, and test for radio noise in the audio.
- Jack and switch solder pads were trimmed at the board edge.

## KiCad board

KiCad 10. `kicad-cli pcb drc`: 0 errors, 2 silkscreen warnings, and 13
unconnected ground/VBUS items because nothing is routed. Limits: 0.1 mm
clearance, 0.2 mm copper to edge. Confirm them with the board house.

| Footprint | Status |
|---|---|
| `LPS3015` | Placeholder pads. Copy Coilcraft's land pattern |
| `ESP32-S3-PICO-1` | From the package outline. Check Espressif's land pattern |
| `RESERVED_*` | Space only: 1.8 V regulator and level shifter not chosen |
| CS43131 | QFN-40 (CNZ) used, so either package fits. Check the ground pad size |

## Enclosure

Two halves close with three clips. Nothing has been printed and the clips are
untested. Thinnest wall is 0.5 mm, so compare that with the printing service's
minimum before ordering.

Not placed yet: passives, battery leads, test pads.
