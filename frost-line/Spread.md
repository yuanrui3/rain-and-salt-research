# Diagnostic after the full-record test

All 96 planned decisions were negative. Inspection afterward found entries with reported standard deviation zero in each file. The counts per band were 11 for each CR file, 12 for each cold MGS-1 file and 7 for each warmer MGS-1 file. The final rows include zeros and also record warmer temperatures than the initial cold phase. The columns used here do not give a replicate count at each visit. A zero cannot establish perfect accuracy.

Keep the original results and add two retrospective checks, fixed before evaluating the new subsets.

1. At each file's **zero-spread rows alone**, test whether the first three records with all three spreads zero have a nonzero signed area in every two-band projection. Use the determinant of two differences directly. If they do, every finite spread multiplier fails on the full record by those three points alone. Retain failures of this diagnostic.
2. Keep only visits with all three spreads strictly positive. Repeat the four multipliers and four projections, without changing any value. Check that the positive and all-zero sets partition each file and that the zero rows form a suffix. Report any departures. Independently verify all two-band decisions by finding the exact allowable slopes for a line intersecting all rectangles with either sign, also testing a vertical line. Verify row-order invariance.

This changes both coverage of the physical trajectory and the tolerance problem. A different decision does not isolate the reason a spread was zero. Do not infer replicate counts, deposition stage, a pure temperature effect or a successful shading model.
