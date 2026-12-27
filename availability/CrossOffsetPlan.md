# Why did the illumination ranking change?

The [complete crossing](FullCross.md) showed two reversals between assigned and fully crossed mean absolute errors. This retrospective decomposition uses those same observations. Freeze it before inspecting any decomposition. No changes to state, transfer, material fitting, light, registration, weighting or group eligibility. Use all 12 configurations, including replay as a zero-state-error control.

## Separate two questions on the same sites

At each night, phase, grid, site and lamp, compute the signed interaction under four conditions. Let Y use the analytic material on replay states, X the analytic material on the chosen states, and N and L the neural and lookup materials on those chosen states. Set s = X−Y, n = N−X, l = L−X.

Compare two targets. The first asks which fitted material better reproduces the analytic shading of its supplied states, using B = |n|−|l|. The second asks which comes closer to replay, using T = |N−Y|−|L−Y|. The target change introduces an exact offset

    c(s,r) = 2 min(|s|,|r|) when s and r have opposite signs, otherwise 0
    T = B − c(s,n) + c(s,l).

This follows by subtracting the common |s| from both absolute errors. It differs from the [squared normal decomposition](../cancellation/README.md). Compute before averaging. An offset is specific to the chosen target and loss. It does not imply that the forecast improved.

## Reporting and checks

Use the same 10⁻¹⁰ dead band. For assigned, diagonal and fully crossed weights report mean B, both mean offsets, mean T and strict sign agreement of B and T for every configuration. For each A to F comparison report changes in B and net offset and whether a strict sign reversal also occurs for B. Preserve ties. For each forecast row with opposite strict B and T signs report the mixing fraction of replay-target versus supplied-state-target losses at which the aggregate preference ties. Verify by direct weighted absolute losses. This mixes scores, never physical states or light.

Before scoring, test zero, same-sign, partial cancellation, exact cancellation and overshoot with rational arithmetic and extreme unequal magnitudes. Avoid testing signs by multiplying tiny residuals. Verify the identity pointwise within 10⁻¹⁰, confirm replay offsets vanish, and reproduce all original A, D, F scores to within 1.1 × 10⁻¹⁰. Independently compute offsets as reductions in absolute distances on both endpoint probes for every night and cell. Stop on any failed check. Retain all comparisons and no claims of visual or field performance.
