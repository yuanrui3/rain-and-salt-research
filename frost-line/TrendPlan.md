# Does recent warming make the required temperature response less steep?

The [earlier lookup](OrderResults.md) found only eight visits at repeated reported temperatures. A temperature-only table can fit even wildly varying readings at distinct temperatures if changes can be arbitrarily steep. Test the smallest possible maximum change in reflectance per degree, then ask how much it falls if a table also knows whether the last recorded temperature rose. This is a retrospective diagnostic of six already inspected records. No held-out prediction or inference of the physical frost thickness.

## Inputs and controls

Keep the six [pinned files](inputs.txt) separate. For every visit after the first set a flag to one if its reported mean temperature strictly exceeds the immediately preceding mean, and zero for a decrease or a tie. The first visit supplies the previous temperature only. Do not drop visits based on outcome or time gap. Use the same retained visits across all comparisons. This flag is available at the observation time. Updating it needs the earlier reading. It does not specify the unobserved path between measurements or across a time skip.

Reuse the same 450, 550 and 750 nm readings and exact decimal inputs. Use the earlier interval rule, radius equal to the greater of the reported spread and 0.02 for the primary analysis. Repeat at each file's previously published first feasible floor as a sensitivity check. Treat reported mean temperatures as exact coordinates. These are allowance checks, with no thermal uncertainty model. Allow independent functions for each band within each file. Do not impose a shared spectral line or monotonicity.

Compare one function per band for all temperatures with two functions per band selected by the flag. Adding the flag can only lower or preserve the required slope. As a specificity check, rotate the flag sequence by every nonzero circular shift on the retained rows, preserving counts and circular runs. Count every shift including duplicates. Rotations can use future observations and are descriptive controls only.

## Exact objective and decisions

Use a single slope limit across bands, and across both flag values when present. For any pair of visits in the same class, compute the distance between their two closed intervals in each band. Divide by the absolute temperature difference. For a zero denominator take zero for overlapping intervals and infinity for disjoint intervals. The required limit is the largest ratio across pairs and bands, zero if there are no pairs. A singleton class contributes zero.

Necessity follows by comparing the two intervals. For sufficiency in each band and class take the maximum over visits i of lower[i] − L times the absolute distance to temperature i. This function has slope magnitude bounded by L and stays within every observed interval when the pair conditions hold. Thus no regression or temperature bin choice is needed. A tie conflict excludes every single-valued function of those inputs. It need not imply a physical hysteresis loop.

Report each file and allowance separately. Record class sizes and unflagged and flagged limits, including infinities, and numbers of shifted limits strictly below, equal to and above the flagged limit. Claim a strict reduction only for a strictly smaller limit. Call the observed flag uniquely best only if it beats the unflagged control and every nonzero shift. Retain all ties and failures. No pooling, randomization p-value or claim that a flag identifies a causal process.

Before measuring, test synthetic ties, constants, a band-specific obstruction, both empty and singleton classes and circular shifts. Verify finite limits by constructing a feasible assignment and an exact tight pair when positive. For each infinite result require a same-temperature conflict. Check all results by a second traversal in temperature order with an independent feasibility check. Publish the protocol before computing these outcomes. Report only derived summaries and credit the original measurements.
