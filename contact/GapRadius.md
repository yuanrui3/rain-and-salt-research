# How small can the error radius be?

For the [two constants and isolated ramps](GapReach.md), the smallest integer radius permitting a minimal conflict of size T+1 is **floor(T/2)**. This is a statement about that construction with adjustable levels. It does not bound all clipped responses.

For necessity, delete one constant. Every ramp remains, so the reading must rise at least T−1 units. The remaining constant permits a range of only 2R. The deletion must restore feasibility, requiring 2R ≥ T−1.

For sufficiency, take R = floor(T/2), M = 2T, cap 4T and the same two constants M+R and M−R+T−2. The contradiction between the available rise T−2 and compulsory rise T−1 still applies. Set the baseline for ramp k to M plus

    b = max(T−3−R, k−1−R).

Use the same deletion witnesses as before. Their offsets are i−1, i, or i minus one from the omitted ramp onward. The surviving constants allow their respective ranges because 2R ≥ T−1.

Before a retained jump k, offsets lie between −1 and k−1. Afterwards they lie between k−1 and T−1. The lower bounds b ≥ k−1−R and b+2 ≥ T−1−R follow directly from the definition. For the other direction b ≤ R−1 and b+2 ≤ k−1+R follow from 1 ≤ k ≤ T−1 and 2R ≥ T−1. Hence every retained ramp respects the radius. The step check is unchanged.

The [implementation](gap_radius.py) checked all deletions, domain bounds and both relaxed controls through T = 128. Literal state enumeration agreed through T = 5. The [results](gap-radius.txt) give the radius at each length. The smaller-radius test uses the rise inequality directly, without enumerating baseline placements. See the [plan](GapRadiusPlan.md).
