# What a single named site adds to an anonymous snapshot

On the [six-site example](Omission.md), keeping one site's name separates 33 possible past shifts into **31 classes instead of 23**. Merely counting the classes hides a second result. The five-site and six-site snapshots each preserve distinctions the other loses.

We use the original synthetic surface 100 and two downward steps from offset zero. At each visit we pair the two histories at each site, subtract their eight-bit roughness codes and only then discard site names. Every contrast in this example is zero or one. The number of ones therefore specifies the anonymous observation when the panel size is known. The full panel uses sites 0, 1, 4, 7, 11 and 13. The reduced panel always excludes site 13.

| Past shift | Full counts | Reduced counts | Site 13 |
|---:|---|---|---|
| −16 | 3, 2, 4 | 3, 2, 3 | 0, 0, 1 |
| +4 | 3, 2, 4 | 2, 2, 4 | 1, 0, 0 |
| −13 | 3, 2, 3 | 3, 2, 2 | 0, 0, 1 |
| −1 | 4, 2, 2 | 3, 2, 2 | 1, 0, 0 |

The first two shifts agree in the full column and disagree in the reduced one. The last two reverse that conclusion. No lookup using just one column can always reproduce the other. This is a deterministic example of incomparable observation rules in the [Blackwell order, as reviewed by Rauh and colleagues, theorem 1](https://arxiv.org/pdf/1701.07602#page=2). Randomizing the lookup cannot help with exact reproduction. Identical inputs would need two different point masses as outputs.

## Why a tag suffices

At each visit subtract the reduced histogram from the full one, bin by bin. Exactly one count remains. Its bin identifies the omitted site's reading, even if several sites gave that value. Conversely, add the named reading to the reduced histogram to reconstruct the full one. This argument holds for any finite alphabet when exactly one known site is omitted from otherwise identical measurements.

The two histograms together thus contain exactly the information in the five anonymous readings plus one named reading. The joint observation yields 31 classes, compared with 25 for the reduced panel and 23 for the full panel. The joint calculation assumes access to both measurements of the same state. It cannot recover the tag from a single histogram alone.

**The same count can conceal different ambiguities.** After seeing 31 classes, we compared the result with the 31 from [anonymous tracks](Identity.md) on the same walk. Tracks distinguish shifts −15 and −4 while the tag does not. The tag distinguishes −3 and +6 while tracks do not. Of 528 shift pairs, two favor each readout and the remaining 524 agree. This follow-up concerns the existing example only.

## How much additional information would suffice?

Suppose both parties have the source observation and the sender also knows the desired target. For each source value, list the distinct target values consistent with it. If the longest list has length m, a fixed message needs ⌈log₂ m⌉ bits. Different targets on that list must receive distinct messages. Sending the index within a shared list achieves the bound.

| Source → target | Longest list | Bits for the entire three-visit record |
|---|---:|---:|
| Full → reduced | 2 | 1 |
| Reduced → full | 3 | 2 |

The [check](test_tagged.py) reconstructs the codes independently, assigns indices and tests all 528 shift pairs. It also checks 84 binary matrices with two visits. The [calculation](tagged.py) and [plan](TaggedPlan.md) concern the known table and a sender with the necessary side information. They give no estimate of storage savings in a game.

## Relation to prior work

[Zhang, Slawski and Li, equation 2](https://arxiv.org/pdf/1909.02496#page=2) use one unknown row permutation across several measurement vectors. This preserves the correspondence within each row, as in our [anonymous tracks](Identity.md). [Krishnamurthy, equation 2](https://par.nsf.gov/servlets/purl/10518483#page=1) hides row identities at each time in a stochastic estimation problem. Our separate snapshots likewise retain no cross-visit labels. [Chen and Wang, page 3](https://arxiv.org/pdf/1805.03554#page=3) relate symmetric decisions to histograms for anonymous heterogeneous sensors.

We use these established observation models to interpret a fixed, rounded material table. Our question is which candidate shifts remain distinguishable. We do not estimate a permutation, learn unknown system parameters or infer error probabilities from these counts.

Run `python3 contact/test_tagged.py` from the repository root.
