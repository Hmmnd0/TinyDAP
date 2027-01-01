# Rev A board and enclosure

**Not for manufacture.** The schematic is drawn and the 6-layer board is fully
routed and matches it. Nobody experienced has reviewed it yet: see
[REVIEW.md](REVIEW.md). Factory files, parts stock and cost:
[fab](fab/README.md). Live 3D model: https://claude.ai/artifact/3hHoKdxmkr6GLL7wT1nHj3

![Case with rulers, in millimetres](enclosure/tinydap.png)

![Cut through the case](enclosure/inside.png)

| | Now (v3) | First thick version (v1) |
|---|---|---|
| Case | 36.8 x 30.6 x 18.3 mm | 37.8 x 34.4 x 16.7 mm |
| Outer volume (W x D x H) | 20.6 cm3 | 21.7 cm3 |
| Board | 32.45 x 27 x 0.8 mm | 32 x 30 x 0.8 mm |
| Buttons | 3 right, 2 left | 5 right |

A slim 37.8 x 62 x 9.9 mm version was also modelled and not chosen (commit
`70dab85`). Case size excludes the buttons and the card's edge.

![Front of the board](kicad/board-top.png)
![Back of the board](kicad/board-bottom.png)
![Traces](kicad/board-traces.png)

Grey pads are parts without a 3D model, not missing parts.

## What sets the size

The battery and headphone jack do, not the chips. The battery space is
34 x 26 x 6.5 mm, the largest size on a 602530T cell datasheet (400 mAh
minimum / 500 mAh nominal). The case is within about 3 mm of it in width and
5 mm in depth. Going much smaller needs a smaller battery.

v2 got smaller by putting the jack under the screen instead of beside it. v3 is
1 mm thicker than v2, because the finished board has parts on its back, above the
battery.

## Layout and noise

- The buck-boost regulator (U4) is near the bottom edge, about 17 mm centre to
  centre from the DAC (U2) at the top. In v1 it was right beside the DAC.
- The ESP32 sits between the card socket and the DAC, so the SD lines stay away
  from the DAC's analog side.
- Six layers, two of them unbroken ground. Four layers would not route at this
  size: the vias between the ESP32 and the DAC did not fit.
- Clocks and data are kept away from the DAC's filter and headphone traces.

This is good practice, not proof. Noise can only be judged by measuring a
real board.

## Other findings

- **The write-up's ~34 x 29 x 10 mm case (section 26) can't hold the parts.**
- No antenna: Rev A is wired only.
- Jack and switch solder pads were trimmed at the board edge.

## Schematic

[schematic.pdf](schematic.pdf), or open `kicad/tinydap-rev-a.kicad_sch`. Four
sheets, 117 parts including 13 test points. KiCad's electrical check gives
0 errors and 1 warning (an unused level-shifter input tied to ground on
purpose). That check only finds wiring mistakes, not wrong values.

`generate_schematic.py` wrote it. Running it again overwrites any edits made
in KiCad.

| Choice | Why |
|---|---|
| Charge at 200 mA (R4 = 1.5k) | Half the capacity of a 400 mAh cell per hour. Check against the exact cell |
| Battery temperature sensor RT1 | Charger stops when the battery is too hot or cold |
| DAC drives the I2S clocks | They come from the crystal beside it. A pin can switch to the ESP32 driving |
| Crystal: NDK NX2016SA 22.5792M EXS00A-CS09116 | On Cirrus's supported list. The DAC's PLL makes 24.576 MHz for 48/96 kHz |
| PLAY is on GPIO0, not GPIO4 | Hold it during a reset to force USB download mode |
| Hold PLAY about 2 s for off, press to wake | No extra space. Off means deep sleep, so a small drain remains |
| Pinhole reset button SW6 | Restarts a frozen player. Same part as the other buttons |
| TPS22919 cuts SD card power when off | An idle card can keep drawing power. Its pull-ups are cut too |
| USBLC6-2P6, PESD5V0S1BL | Static protection for USB and headphones. On the board. Not yet confirmed by the owner |
| ESP32 pins differ from the breadboard | Chosen so the board could be routed. Map: `firmware/stage1/main/board_reva.h` |

Firmware must: set the DAC's `HPDETECT_INV` = 1 (the jack switch opens when a
plug goes in), hold the DAC in reset until 1.8 V is stable, and stop playback
before the battery side drops under 3.3 V. It must also turn SD power on before
mounting the card, and implement hold-PLAY power-off (not written yet).

Open points:

- Measure battery drain while off on a real board. Weeks to months is only an
  estimate.
- Check that waking with PLAY held never lands in USB download mode, since they
  share GPIO0.
- RT1 has to touch the battery. Check its spot against the real cell.
- Someone experienced should review the charging, battery and audio sheets.
- The crystal Y1 has no supplier yet, and the buttons are pre-order at JLCPCB:
  [fab](fab/README.md).
- The audio circuit has never been built. The first boards are its first test.

## KiCad board

KiCad 10, 32.45 x 27 x 0.8 mm, 6 layers, black. 0 shorts, 0 missing connections
and 0 differences from the schematic. What was checked, what is left in the
report, and what needs an expert: [REVIEW.md](REVIEW.md). How it was routed:
[layout-tools](layout-tools/README.md).

Some vias sit inside part pads, so the factory must fill and cap them.

## Enclosure

Two halves close with three clips. v3 fits the real part positions: 2.15 mm
between battery and board, a 0.15 mm insulating sheet on the battery, and a
1.3 mm pinhole by the jack for the reset button. The model shows no overlaps, and
the sheet is 0.43 mm from the nearest part (the reset button).

The battery's wires must fit in that same gap, and a pouch cell can swell with
age. Have someone qualified check the battery fit.

Nothing has been printed and the clips are untested. Files: `case-front.stl`,
`case-back.stl` and `tinydap.step`, which is the full model with its parts. Thinnest wall is 0.5 mm, so compare that with the printing service's
minimum before ordering.

