# Choosing one light per night can reverse the forecast ranking

The four-bit frost reading improved the forecast in **all 12 comparisons under any fixed mixture** of lights in the specified group. Yet choosing just one light separately for each night could reverse all 12 rankings. Neither blending nor choosing a different light at every site was necessary.

The selector has access to errors against the reference. It chooses separately for each comparison. A player could not make this choice in advance. This is a sensitivity test on the same 512 training nights, with no estimate of typical performance.

[Fixed design](Sharing.md) · [All intervals and decisions](sharing.txt) · [Calculation](sharing.py) · [Independent audit](audit_sharing.py)

## Which choices can reverse the ranking?

Each cell counts comparisons. A reversal requires an actual single-light assignment that favors the other method. Stability for mixtures requires an outer bound that excludes a tie. The same light or mixture applies to both methods, their reference, both weather orders and both actions at each site.

| Choice allowed | Forecasts (12) | Materials with replay states (4) | Materials with forecast states (8) |
|---|---|---|---|
| One direction for the study | 12 stable | 4 stable | 8 reversible |
| One direction per night | 12 reversible | 4 stable | 8 reversible |
| One direction per site and night | 12 reversible | 4 reversible | 8 reversible |
| One mixture for the study | 12 stable | 4 unresolved | 8 reversible |
| One mixture per night | 12 reversible | 4 unresolved | 8 reversible |

For the material comparison with replay states, the table won under every single direction and every assignment of one direction per night. The bounds for mixtures were too loose to decide the four corresponding cases. The [site-specific study](Local.md) found reversals with arbitrary mixtures per site. Here one direction per site already sufficed.

## A concrete forecast comparison

The score is the mean absolute error in how reversing the weather changes the shaded response to defrost. Subtract the score without the arrival reading from the score with it. Negative favors the reading.

With analytic shading, a two-second replay and eight in-plane lights, the gap was −0.026069 when we averaged errors over the separate lights. The most unfavorable single direction shared across the study still gave −0.012377. Any common mixture gave at most −0.009693, rounded. Allowing a direction per night raised the worst attainable gap to +0.009191. The 64 sites on each night all used the same direction.

A single fixed direction can favor a different method than the average over directions. Changing directions between nights also lets the selector align with which nights a method handles poorly. The result shows why reporting how illumination was selected matters even if no temporal filter is used.

## Reading the evidence

The report gives the original gap followed by five triples in table order. Each triple contains the lower endpoint, upper endpoint and decision. The first three intervals are attainable. The last two are outer bounds on mixture scores. Every reversal in a mixture row is witnessed by an allowed pure choice. The forecast interval under a common mixture excludes zero even with the conservative bound.

Run `python -B display/test_sharing.py`, `python -B display/sharing.py` and `python -B display/audit_sharing.py` from the repository root. The audit recomputes lighting from angles, evaluates the chosen directions on the two residual arrays separately and reconstructs the bounds through the sign disagreement terms. It checks 264 numeric entries and 120 decisions. The small fixtures show that loose bounds can straddle zero even when no reversal is possible.
