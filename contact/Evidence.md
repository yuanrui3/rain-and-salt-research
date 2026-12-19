# When did the contact end, and when did its effect disappear?

**In one invented example the object lifted between seconds 3 and 4, a storage record disappeared at second 6, and the physical response fell below resolution between seconds 8 and 9.** These are three different observations. Neither an eviction timestamp nor a visible mark establishes the other two.

[Fixed rules](Witness.md) · [Validator](witness.py) · [Cases and independent checks](test_witness.py) · [Every observation after the capacity event](witness.txt)

## Evidence required

We crossed hit and miss with two storage capacities and monitored one site once per second. A hit required a collision flag, pressure above a declared threshold and independent separation evidence. A miss needed positive clearance and zero pressure. The validator checked every timestamp, object, site and history identifier, then compared witnesses across storage policies. A second record entered at 6 s. It displaced the contact record only at limited capacity.

The physical observation remained available independently of the record. We subtracted the miss level from the hit level under each policy. Absolute differences strictly above 0.01 mm counted as resolved. To bracket the last observed loss, we required at least three consecutive unresolved readings through the end of monitoring, spanning at least two seconds. A rebound restarted the count. An early stop could leave the effect right-censored or the storage comparison incomplete.

## What would a response-only score miss?

The ordinary effect was 0.08 mm at seconds 2 through 8 and zero otherwise. In these stress tests we changed the limited-capacity measurements from second 6 onward. Each cell reports the number of affected readings out of seven, including the reading at second 6.

| Change at limited capacity | Hit level differs | Miss level differs | Signed response differs |
|---|---:|---:|---:|
| Remove just the record | 0 | 0 | 0 |
| Clear the effect immediately | 3 | 0 | 3 |
| Keep the effect through second 10 | 2 | 0 | 2 |
| Add 0.04 mm to both levels | 7 | 7 | 0 |
| Reverse the effect | 3 | 0 | 3 |
| Halve the effect | 3 | 0 | 3 |

The shared offset changed every level after the capacity event but left the response exactly correct. The reversal changed the sign without changing the magnitude. Retain both endpoint measurements and the signed response. Report loss, persistence, sign reversal and magnitude separately.

Stopping at second 10 gave two small readings after the ordinary effect. The validator withheld a loss bracket. Monitoring through second 11 supplied a third reading and allowed a bracket between 8 and 9. In another case the effect returned at second 11. The previous apparent clearing could no longer stand, and the observation ended too soon to bracket its final disappearance.

## Reproduction and limitations

Run `python contact/test_witness.py` with assertions enabled. A queue simulation independently creates the record fields. The validator accepted 15 constructed histories and rejected 34 invalid variants. Forward and backward scans agreed for all 4,088 possible resolved or unresolved sequences after the two baseline readings, over windows ending at seconds 4 through 12. Report entries after `bracket` are the last resolved second, the next second and the remaining observed duration from that next second. Errors are limited minus ample, in micrometres.

The examples test an evidence rule. They are separate from the [earlier film replay](../restart/README.md). They cannot verify instrument independence, real contact, permanence after observation ends, renderer behavior or the frequency of any failure.
