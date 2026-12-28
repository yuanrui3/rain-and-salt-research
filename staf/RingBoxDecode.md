# Comparing attainable readings instead of template centers

We kept the [same observations](RingDecode.md) and replaced each nominal template with the interval of codes each reading can attain. The score is the largest distance to any of those intervals, minimized over the three schedules per history. **With the correct material in the bank, all 96 panels per design stayed strictly correct** under every allowed perturbation.

The reason is direct. The true template box contains the observation, so its score is zero. No opposing box intersects it. The opposing score is therefore at least one code. This guarantee uses the stipulated brightness error, unit gain and knowledge of the actual material.

## What if the bank uses the other material?

| Lamps | Actual → bank | Correct at worst | Tie at worst | Wrong possible | Covered by own order | Covered by actual schedule |
|---:|---|---:|---:|---:|---:|---:|
| 4 | Reference → neural | 79 | 17 | 0 | 55 | 51 |
| 4 | Neural → reference | 81 | 15 | 0 | 56 | 55 |
| 5 | Reference → neural | 72 | 24 | 0 | 42 | 38 |
| 5 | Neural → reference | 75 | 21 | 0 | 46 | 44 |

All unperturbed panels were classified correctly. An actual panel is covered when every possible observation belongs to at least one correct-order box from the specified bank. The final column limits that check to the actual update schedule. In the four-light reference-to-neural test, 79 panels stayed strictly correct but only 55 were covered. For the other 24, the right order was always closer even though some observations were outside every bank box. A decoder that must justify an answer by feasibility would need to abstain there.

The change is not uniformly favorable. The four-light nearest-center rule had only seven worst-case ties for each mismatched bank. With boxes that rises to 17 or 15. Including both materials restores coverage for every panel here by construction, with no overlap between orders.

## What did the fifth light do?

On reference surface 1, AB with four updates, a permitted reading gives distances 1, 1, 1 to the three correct reference centers and 2, 3, 3 to their opponents under four lamps. Including the vertical readings changes the correct distances to 3, 3, 3 while leaving the opposing distances unchanged. At site 5 the overhead code can be 201 even though the nominal code is 204. The absolute code score makes no allowance for that range.

The [full witness](ring-box-decode.txt) includes all readings. Even with all four side lights held at their nominal codes, varying only the overhead readings allowed strict errors on 14 of 96 reference panels with the reference bank. The [implementation](ring_box_decode.py) checks every minimum by counting code vectors outside the competing boxes and compares 625 small examples with exhaustive enumeration. The [plan](RingBoxDecodePlan.md) follows inspection of the point-template failures.

[One changed reading](RingSparse.md) suffices to reverse some nearest-template decisions.

[A corrupted site or lamp](RingFault.md) tests whether the distinction survives arbitrary replacement of a group of readings.
