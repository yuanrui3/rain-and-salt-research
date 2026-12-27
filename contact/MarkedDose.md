# Any signed action at one point inside a skip

At cap 255, returning the final depth for every possible initial byte and every signed dose from −255 to +255 requires **39 bits**. The [signed unit query](MarkedBoth.md) needed 26. Keeping independent records for the history before and after the action would cost 45 bits jointly or 46 in two separate fields.

The difference appears already at cap two. Start with a reset to zero before the marker. After the marker either reset again or subtract one with clipping. Doses −1, 0 and +1 always leave zero. A dose of +2 leaves zero after the reset and one after the single subtraction.

## What can a dose sweep recover?

Write R(x;a,w) = min(w, max(0,x−a)). The depth just before the action is p + R(x;a,w). The remaining weather acts on a depth y as c + R(y;b,h). With dose D, clipping the intermediate state to [0,N] does not change the final expression, since the suffix ramp is already flat beyond both bounds. Thus

    final(x,D) = c + R(R(x;a,w) + D; b−p, h).

If h=0, only the final constant matters. Otherwise the extreme doses reveal c and c+h. At fixed x the first rising edge in the dose sweep starts at D = b−p−R(x;a,w). This edge always lies within the sweep. Its location at x=0 reveals b−p. Subtracting the remaining edge locations from that first one recovers the prefix shape, including its width and, if it rises, its start. The separate values of b and p are unnecessary.

## Counting the recoverable choices

For each w>0 there are N−w+1 prefix shapes. At zero width there is just one. For suffix width h>0 let t=N−h+1. There are t suffix floors. The difference b−p takes every value from w−N to t−1. For a nonnegative difference use p=0, and for a negative difference use b=0.

Let T be the sum of 1 through N and Q the sum of their squares. There are T+1 prefix shapes. Summing N−w across these shapes gives N+Q−T. Thus for a given t we have t times ((T+1)t + N+Q−T) responses. Summing over t and adding N+1 constant suffixes gives

    N+1 + (T+1)Q + (N+Q−T)T.

At cap 255 that is 361,884,423,936 responses. Distinct descriptors give different answers to some query. The [direct index](MarkedDoseCodec.md) attains the fixed width. The leading term grows as N⁵/3, compared with N⁶/9 for two unrestricted maps. Neither count includes metadata or a second intervention time. The [sequence extension](MarkedSequence.md) allows multiple intervention times.

[Independent enumeration](test_marked_dose.py) confirmed exact set equality through cap seven, including reconstruction, reflection and projection to unit choices. [Plan](MarkedDosePlan.md) · [Calculation](marked_dose.py) · [First discrepancy between query types](marked-dose-check.txt) · [Widths](marked-dose.txt). Columns give cap, total count and bit widths for unit queries, full doses, joint storage of independent maps and two separate maps.
