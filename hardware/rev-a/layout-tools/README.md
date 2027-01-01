# Layout scripts

How the Rev A board was placed and routed. Kept as a record. They contain paths
to a temporary folder, so they won't run as they are.

`build.py` loads the parts, `place.cpp` places them, `route.cpp` routes
(`route 1 450 .2`, with `VAR="90 22.05 90"` for build and finish), `finish.py`
writes the board, `post.py` makes the last small fixes, `link.py` ties it to the
schematic, `black.py` adds the layer stack and black finish. `crit.py`, `eng.py`
and `parity.py` are the extra checks listed in [REVIEW.md](../REVIEW.md).

**Re-running these overwrites hand edits. From here on, edit the board in KiCad.**

## Factory files

`fab.py` still works. From `hardware/rev-a`, export the placement with
`kicad-cli pcb export pos --format csv --units mm -o pos.csv kicad/tinydap-rev-a.kicad_pcb`,
then run `python3 layout-tools/fab.py pos.csv`. Its prices and stock are fixed
numbers from 2027-01-01. Board files come from `kicad-cli pcb export gerbers`
(with `--check-zones --subtract-soldermask`) and `kicad-cli pcb export drill`
(`--excellon-separate-th`).
