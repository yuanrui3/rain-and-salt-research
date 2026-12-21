# Can slope histograms at every spacing detect a changed surface?

**No.** Suppose the first visit records profile A exactly. After a gap the surface either stays at A or changes to B. Both endpoints have identical height histograms and the same signed slope histogram at every integer spacing. Yet switching to B changes the normal on **16 of 31 intervals**. Even a perfect record of the initial surface cannot distinguish the two histories from these summaries alone.

[Plan](OffsetsPlan.md) · [Computation](offsets.py) · [Independent checks](test_offsets.py) · [Numbers](offsets.txt) · [Figure source](offset_figure.py)

![Two profiles, their diffuse responses and the sixteen intervals where the normals differ.](offsets.svg)

For a renderer, a histogram can describe how much local contrast to expect over a patch. A return visit asks which part of the patch changed. In this example one bit recording whether sample 2 exceeds one tick distinguishes the two final states, provided the decoder already knows both candidates. This says nothing about the rate needed for an unrestricted surface. The index starts at zero.

## Why all distances agree

Use four blocks of eight samples. Add a constant of one tick and a block offset from (0, 2, 1, 0). The local heights in each block are

| Profile | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | 1 | −1 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 1 | −1 | 0 | 0 |

Write A’s local heights as u. B uses −u in reverse order. Here u has a symmetric multiset of heights, so all four blocks retain their height histograms. The first and last two samples also agree. The complete profiles are distinct even after allowing circular shift, reversal, vertical sign and vertical offset together.

Take any two samples in order in A. Call their block numbers b and c and their local indices i and j. In B use blocks b and c again, with local indices **7−j and 7−i**. The separation is unchanged, since the local contribution is still j−i. The local height difference becomes (−uᵢ)−(−uⱼ) = uⱼ−uᵢ. The difference of the two block offsets stays the same. This operation undoes itself, so every pair is matched once. It works across block boundaries as well as inside each block. All 496 sample pairs participate, with no periodic extension.

This argument works for any common block length after replacing 7 by the last local index. Symmetry of the local height histogram is needed here to match the heights themselves. The signed difference argument needs no such assumption.

[Sanner et al., §§2–3](https://arxiv.org/pdf/2106.16103) relate finite differences at multiple scales to surface statistics. [Acharya et al., §4](https://arxiv.org/pdf/1403.2439#page=5) use interleaving to construct strings with identical substring compositions. On the line of adjacent slopes, reversing the internal slopes of each repeated block preserves the connecting slopes here. A longer increment is a sum over a consecutive part of that line. We use this known ambiguity to test what a renderer can infer at a fixed location.

## What any common prediction loses

A tick is one quarter of the sample pitch. For a forward slope s, use the unit normal (−s, 0, 1)/√(1+s²). For each of two lights use the positive part of the dot product. These are independent, unitless diffuse responses, without shadows or tone mapping.

| Response | Histograms agree | RMS change A to B | Minimum worst-case RMS for unrestricted output |
|---|---|---:|---:|
| Normal vector | Yes | 0.264385 | 0.132193 |
| Right light (0.6, 0, 0.8) | Yes | 0.127007 | 0.063504 |
| Left light (−0.6, 0, 0.8) | Yes | 0.189569 | 0.094784 |

Take the Euclidean norm over all components and intervals and divide by √31. For any single prediction shared by the two histories, the sum of its two distances is at least the distance between targets. The larger error must therefore be at least half the listed RMS change. The arithmetic midpoint attains that bound for each unrestricted output separately. The midpoint of two different unit normals is shorter than one. A decoder constrained to unit normals retains the lower bound without the attainability guarantee. Subtracting the same initial response from both targets gives the same bounds for a predicted change.

Run `python -B hodge/test_offsets.py`, `python -B hodge/offsets.py` and `python -B hodge/offset_figure.py`. The check pairs all intervals, excludes 128 transformations with arbitrary vertical translation, detects an altered profile and recalculates errors from integer transitions at 48-digit precision. This construction tests loss of location in a summary. It gives no prevalence estimate, perceptual threshold or claim that a particular physical process moves between these surfaces.
