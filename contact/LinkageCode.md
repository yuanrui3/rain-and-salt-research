# Can the materials flag a wrong join before contact?

[Plan](LinkageCodePlan.md) · [All settings](linkage-code.txt) · [Calculation](linkage_code.py) · [Independent checks](test_linkage_code.py)

On this grid, yes. We compared the neural material’s two horizontal normal components at two seconds, before the stamp. Each component was rounded to an unsigned eight-bit code over [−1, 1]. A link passed if both codes agreed. Unlike the [residual check](LinkageScreen.md), this comparison needs no analytic reference to accept or reject a link. We still used the analytic material to evaluate the result.

We kept the one-centimetre limit, identical paired depth histories and one permutation across all times. The last column is the largest possible table minus neural normal error at three seconds, in millionths. A positive gap favours the neural method. Each row reports separate maxima for moved sites and error gap.

| Check | Allowed directed mislinks | Maximum sites moved | Worst gap |
| --- | ---: | ---: | ---: |
| None | 688 | 212 | +35.984 |
| Neural, 6 bits per component | 420 | 164 | −27.391 |
| Neural, 8 bits per component | 336 | 116 | −94.569 |
| Neural, exact | 318 | 98 | −99.384 |

Eight-bit agreement rejected all 44 wrong links in the [minimum example](LinkageSwap.md). More importantly, no passing permutation reversed the ranking at 3, 7 or 8 seconds. **The ranking was protected even though 116 sites could still be misplaced.** With exact values the 102 initially dry sites all share the flat normal. Of these, 98 could still move at once.

The output test assumes reproducible pre-contact predictions and measured depth histories. If canonical grid coordinates are available, [a single bit](LinkageParity.md) gives a stronger guarantee for axial neighbours. [Allowing code disagreement](LinkageTolerance.md) weakens the output test.
