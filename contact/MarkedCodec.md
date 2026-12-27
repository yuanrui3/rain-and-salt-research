# Recovering the two endpoints directly

Use the [counted pairs](Marked.md) for a known cap N. First put the N+1 unchanged constants in floor order. Then put constants with a nonempty effect in floor order and, within each floor, order by the first affected input. Omit the impossible proper suffix at N=1.

For nonconstant maps, put d=N−w in increasing order. Within each block encode the left and right choices by

    left = 2a − L
    right = 2c + R
    position = (2d+1) left + right.

Each coordinate runs from zero to 2d. At d=1 omit position four and shift later positions back one. The number of preceding ramp pairs is d(4d²−1)/3 minus one if d≥2. This formula lets us find the block by binary search. The decoder restores the skipped position before dividing by 2d+1. The parities give L and R. The endpoint query then needs only a clipped ramp and an interval membership test.

The [encoder](marked_codec.py) accepts the complete pair of tables and rejects a pair if decoding its proposed rank fails to reproduce any entry. Reading those tables takes linear time in N. Locating the block during decoding uses logarithmically many comparisons, with no enumerated table. The width counts exclude shared code, cap metadata and temporary memory.

## Why waiting changes the answer

Adding one after the entire history predicts exactly one pair per baseline, always attainable by placing the marker last. It therefore gives the right paired map for 5,559,936 of 22,173,950 distinct pairs at cap 255. For the other 16,614,014 pairs it fails at some input. These are counts over distinct response functions. Many different histories can have the same response.

A dense field at cap 255 needs 25 bits, leaving 11,380,482 unused bit patterns. A separately byte-aligned record uses four bytes. The decoder rejects every index outside the valid range. The [tests](test_marked_codec.py) cover all reachable responses and unused patterns through cap 12, block boundaries through cap 65,535 and every input of 256 sampled records at cap 255.

[Plan](MarkedCodecPlan.md) · [Results](marked-codec.txt). Columns are cap, pair count, exact delayed guesses, remaining pairs, bits, padded bytes and unused codes. The [merge operation](MarkedMerge.md) preserves the action across chunks.
