# Six registered bytes suffice without a surface label

For the [same 9,216 comparisons](RingUnlabelled.md), we selected fixed site and lamp coordinates and kept the raw bytes. **Six readings were necessary and sufficient** for this restricted record. Both designs had nine optimal sets. The first in site then lamp order was (0,3), (1,0), (1,2), (5,2), (10,1) and (13,1), with indices starting at zero.

Keeping whole sites instead required five sites, with 20 optimal choices. That costs 20 bytes with four lamps or 25 with five. Keeping whole lamps required only lamp 1, at 16 bytes. The smaller two-rank record with a group bit occupies 17 bits or three padded bytes. It needs an external surface label and ranks computed from many sites. The six raw bytes require correct site correspondence. These costs exclude the shared decoder and all metadata common to the records.

For each opposing pair list the coordinates that can distinguish it under all admitted errors. The [report](ring-pixels-complete.txt) exhibits six pair lists with no shared coordinate. A successful record needs at least one choice from each list. We enumerated their Cartesian product and checked every choice against the full comparison. Any six-position solution must appear in that product. A separate recursive minimum search agrees. The report also gives a pair that admits a match after each individual removal from the first solution.

The [plan](RingPixelsPlan.md) and [code](ring_pixels.py) concern fixed raw byte selection on inspected synthetic training panels. The bound does not cover nonlinear encodings, unknown exposure or new surfaces.

[Changing the time of observation](RankTime.md) tests these same six bytes without selecting new positions.
