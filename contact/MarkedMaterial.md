# Does storing only the final material save more space?

In the [signed dose sequence](MarkedSequence.md), suppose the only answer we need is the final roughness byte and three normal bytes at a known surface coordinate. In the two inspected phases, the median saving over 221 registered sites was **two bits** for each material, both with no interventions and with 64. At 64 interventions the saving ranged from two to three bits. The exact depth record then takes 1,053 bits. A much smaller output alphabet does not guarantee a much smaller record for answering every possible query.

## Which distinctions survive a final lookup?

Let Z list the known labels for depths zero through N. It can repeat labels and need not be monotone. A nonconstant ordinary ramp reads a contiguous part of Z, with a possible plateau at either end. Trim consecutive duplicate labels only at the ends, leaving the first and last changing edges. Call the surviving string a word. Its L edges include any internal repetitions. Count each distinct word once.

Write C for the number of single labels, W for the number of words, and P for the sum of N−L+1 over the words. With no interventions there are C+P response functions. A constant can be any single label. Each word can be positioned at any of N−L+1 input starts by a clipped ramp. The output table uniquely reveals both the trimmed string and its start.

Now allow k≥1 choices and take the shape counts A and B from the preceding k−1 choices. Fix a normalized prefix of width w. Sweeping the last dose across its full range traverses every suffix input. If the sweep is nonconstant, it exposes the same word for every earlier query. The first changing edge moves by exactly the negative of the earlier normalized response. Its largest position therefore determines the relative shift and the positions together recover the prefix shape. A word with L edges permits shifts from w−N through N−L. Summing the resulting N−L+1 plus N−w choices gives the exact count

    C + P A + W B.

A constant table needs zero bits. For any nonconstant table P and W are positive. At fixed cap, the count then stays between positive constant multiples of A+B. The limiting number of bits per additional choice is unchanged. The result concerns exact labels at one known site, without later continuation or an ability to recover depth.

## Registered surface test

We evaluated 256 depth levels for the analytic and neural materials, using phases 142 and 251. Roughness was rounded to a byte and normal coordinates were shifted and scaled from [−1,1] before rounding. The [scalar evaluation and suffix comparison](test_marked_material.py) checked all codes, counted distinct words independently using common prefixes and verified every ternary label table through cap three with up to two choices. The zero-bit normal-only case merits a [rounding check](MarkedPlateau.md).

[Plan](MarkedMaterialPlan.md) · [Calculation](marked_material.py) · [All results](marked-material.txt). Rows give material, phase, channel, number of choices, minimum, median and maximum bit savings and number of ties with the depth width. These are synthetic material labels, without a perceptual or hardware test. A [direct decoder](LabelIndex.md) realizes the count.
