# Factory files

**Don't order yet.** Nobody experienced has reviewed the board, and the crystal
has no supplier. See "What blocks an order".

| File | What it is |
|---|---|
| `tinydap-rev-a-gerbers.zip` | Board files: 6 copper layers, mask, paste, silkscreen, outline, drills |
| `bom-jlcpcb.csv` | Parts list in JLCPCB's column format |
| `placement-jlcpcb.csv` | Where each of the 100 parts goes |
| `parts-stock.csv` | Price and JLCPCB stock of each part on 2027-01-01 |

Exported from `kicad/tinydap-rev-a.kicad_pcb`. Export again after any board
change: see [layout-tools](../layout-tools/README.md).

## Order settings

6 layers, 32.45 x 27 mm, 0.8 mm thick, black, ENIG, 1 oz outer and 0.5 oz inner
copper, **epoxy filled and capped vias**, 0.2 mm holes with 0.45 mm pads. Copper order: F_Cu,
GND1, SIG, PWR, GND2, B_Cu. Parts are on both sides, so JLCPCB's Standard
assembly is needed. Its smallest size is 70 x 70 mm, so the boards must go in a
panel with edge rails. The card socket, USB, jack and buttons reach the board
edge, so leave gaps there. The panel is not drawn.

**Check every part's rotation and pin 1 in the factory's preview.** KiCad and
JLCPCB often disagree on rotation, and this has not been checked.

Solder by hand afterwards: the screen's tail (J4) and the battery wires (J5).

## What blocks an order

1. **Crystal Y1.** NDK NX2016SA 22.5792M EXS00A-CS09116 was not found at
   JLCPCB or in a parts search. Neither were Cirrus's two other listed
   crystals. The DAC needs 5-8 pF load, 100 ohm ESR or less, 0.8 pF shunt or less and a 200 uW drive
   rating. The crystals JLCPCB had in stock don't meet that. Ask NDK, a
   distributor or JLCPCB's parts sourcing for a quote. Otherwise the board must
   change to a clock oscillator.
2. **Review.** See [REVIEW.md](../REVIEW.md), mainly the L1 pads and the
   display tail's contact side.

## Parts to watch

| Part | Problem | Way out |
|---|---|---|
| U5 TPS7A2018PDQNR | 6 in stock at JLCPCB | TPS7A201825PDQNR (C2876065, 212 in stock) has the same pins and gives 1.825 V, inside the DAC's limits. Not swapped in |
| SW1-6 SWT0005-015516SSA | 0 in stock at JLCPCB, pre-order only | Newark and TME listed about 3,000 each. Would have to be sent to JLCPCB |
| U2 CS43131-CNZR | 110 in stock | The reel version of the same chip |
| J3 card socket, U1 ESP32 | 328 and 446 in stock | |
| J4 Winstar screen | Not at JLCPCB. DigiKey showed about 4 at $5.24 in a search result, not confirmed | Buy before ordering boards |

## Cost estimate

US dollars, from public price pages on 2027-01-01. **Not a quote.** It assumes
2 boards per panel, 5 bare panels and 2 panels assembled, so 4 finished boards.

| Item | About |
|---|---|
| 5 bare panels, 75 x 70 mm, black, filled vias, 0.2 mm holes | $120 |
| Shipping | $26 |
| Parts at JLCPCB, $29.80 per board | $119 |
| Assembly: setup $51, stencil $16, loading 40 parts $61, fixture $16, X-ray and joints about $6 | $151 |
| Screens, 4 at about $5.24 | $21 |
| **Total** | **about $437, or $110 per finished board** |

Not included: crystals, batteries, cases, tax, minimum part quantities, button
pre-order or shipping, hand-soldering fees and any extra panel fee. Assembling fewer boards
saves mostly on parts, since most other fees are fixed.
