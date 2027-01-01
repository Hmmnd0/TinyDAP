# Rev A design review

For an experienced board designer. **No human has reviewed this board yet. Don't
order it before someone has.** Files: `kicad/tinydap-rev-a.kicad_pro` (KiCad 10)
and [schematic.pdf](schematic.pdf).

Board: 32.45 x 27 x 0.8 mm, 6 layers, black. Front / ground / signal /
3.3 V + 4 nets / ground / back. Traces 0.1 mm, power and headphones 0.25 mm,
vias 0.45 mm with 0.2 mm holes, 310 vias of which about half are in pads.

## Already checked

| Check | Result |
|---|---|
| KiCad design rules | 0 shorts, 0 missing connections. 10 "starved thermal" errors and 1 silkscreen warning remain, see below |
| Schematic against board | 117 parts and 427 pins, 0 differences |
| Firmware pin map against schematic | Matches. Not compiled |
| Planes | Both ground planes and the 3.3 V plane are one piece each |
| ESP32-S3-PICO-1 pads | Match figure 6-1 of datasheet v1.2. Espressif gives no separate land pattern there |
| Other chips | KiCad library footprints for the TI, USB, crystal and passive parts |
| JLCPCB limits (read 2027-01-01) | The spacing limits are in `tinydap-rev-a.kicad_dru` and the project rules, and pass |
| Filter pins | FILT+ trace 1.4 mm, FILT- 1.0 mm. Nearest clock or data trace 0.7 mm |

"Starved thermal" means a ground pad has one thin link to the surface copper
instead of two. Ground pads are also joined to the ground planes by vias.

## Please look hard at

1. **Coil L1.** Pads come from KiCad's LPS3010 footprint, the same Coilcraft
   family. Coilcraft's own LPS3015 drawing could not be opened. Compare them.
2. **Battery and charging.** Charge current, temperature sensor, polarity,
   reverse connection, and insulation between the cell and the parts on the back.
3. **U4 buck-boost.** Hot loops, 0.25 mm switch traces (one short stretch is
   0.2 mm), 5 or 6 ground vias under the chip.
4. **VBUS and SYS are 0.25 mm traces**, about 27 and 38 mm in total. Is the
   voltage drop acceptable at 500 mA?
5. **DAC capacitors.** Cirrus wants the small ones on the same side as the chip.
   Most are on the back. C23 is about 3 mm from VCP and C27 is 3.4 mm from -VA.
6. **Headphone traces.** Left 11.5 mm, right 22.4 mm. One data trace passes
   0.32 mm from the right output. Do the two HPREF traces join ground in the
   right place at the jack?
7. **USB data.** 32 and 35 mm with several vias, not routed as a proper pair.
   The ESP32 only runs USB at 12 Mbit/s.
8. **Black solder mask** needs 0.13 mm between openings. U2 and U7 have 0.15 mm
   between pads, so solder bridges are a risk if the factory enlarges openings.
9. **Display tail.** Which way the contacts face, and that pin 1 is at the right
   end seen from the front. Check against the Winstar drawing.
10. **CS43131 ground pad** is 3.6 mm. The chip's is 3.4 to 3.6 mm.

## Board house

From JLCPCB's public pages: 0.8 mm boards, black, and 0.45/0.2 mm vias are
listed. Vias under 0.45 mm cost extra, so these avoid that. Resin-filled vias
are described as free on boards with 6 or more layers. The public quote page
accepts 6 layers, 0.8 mm, black, ENIG and filled vias together: $81.90 to $118.48
for 5 bare boards on 2027-01-01, plus $25.54 shipping. The range depends on how
the vias are priced. Parts, assembly and
panel: [fab](fab/README.md). No files were uploaded.
When ordering, ask for filled and capped vias.

- https://jlcpcb.com/capabilities/pcb-capabilities
- https://jlcpcb.com/help/article/pcb-via-covering
