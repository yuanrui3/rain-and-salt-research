# Moving one bend reverses the ordering

**Moving the point where roughness starts increasing faster reversed which predictor was more stable.** Both examples used all 164 synthetic storm pairs and identical continuous frost predictions. Roughness increased with frost in both examples. The slope before the bend was 0.18 and the slope after it was 0.66. We changed only the location of the bend.

[Design published before computing the extrema](https://github.com/yuanrui3/rain-and-salt-research/blob/b891c5ab6bc84dcc40589ac7abc36ef4e30702ba/spill/HingePlan.md) · [All 24 witnesses](hinge.txt) · [Quadratic comparison](RankingResults.md)

For each storm we took wet-first minus dry-first roughness under each of two update schedules, then subtracted the early contrast from the late one. The table gives RMS drift across pairs, multiplied by a million. The training weight penalized changes in the state contrast across schedules. Smaller drift means greater stability under that change of schedule. Accuracy against a physical reference is a separate question.

| Bend at frost fraction | Lower weight | Higher weight | Higher minus lower |
|---:|---:|---:|---:|
| 0.401469 | 422.40 | 483.20 | +60.81 |
| 0.501761 | 229.99 | 161.98 | −68.01 |

We evaluated the bends at full precision and rounded each column independently. The differences are small in absolute roughness units. The two bends attain opposite extrema of the normalized squared gap. They were selected from the inspected inputs to test a universal statement. They have no special status as calibrated frost thresholds.

## What survives the material change?

The [quadratic family](RankingResults.md) gave more drift at the higher weight for every allowed curve on the full sample. That conclusion fails for a continuous piecewise linear response with one change of slope. The two families overlap. Neither contains the other.

The table uses “both” when different laws can give opposite rankings and “higher” when the higher weight always has more drift. Both arithmetic paths agreed in every case. The slope can stay constant in either restricted class.

| Pairs | Input | Threshold intervals | Slope falls or stays level | Slope rises or stays level | Either |
|---|---|---:|---|---|---|
| All 164 | Continuous | 820 | both | both | both |
| All 164 | Eight-bit | 123 | higher | both | both |
| Omit 30 | Continuous | 812 | both | both | both |
| Omit 30 | Eight-bit | 122 | higher | both | both |

Only the scoring step omitted pair index 30. The smallest normalized gap for eight-bit frost and a nonincreasing slope was positive at 5.784 × 10⁻⁸ on the full sample. Allowing an increasing slope brought the minimum to −3.390 × 10⁻⁶. Rounding therefore provided no general protection against reversal.

## Does the reversal require a sharp corner?

A post hoc bound shows that these two examples survive a small amount of smoothing. Let x = f−t and replace max(x,0) inside [−w,w] by (x+w)²/(4w). The pieces match in value and first derivative at both ends. The derivative stays between zero and one, and the change in the positive part lies in [0,w/4]. Both bends are far enough from the endpoints to leave the response at zero and one unchanged.

With w = 0.0001 and a slope increase of 0.48, each cell increases by at most 12 millionths after masking. Two cells enter with each sign. Each signed contrast therefore changes by at most 24 millionths, and so does its RMS by the reverse triangle inequality. The difference of two RMS values changes by at most 48 millionths. Both observed margins exceed that bound. The opposite rankings thus also occur with continuously differentiable responses. This argument gives a sufficient smoothing width. It does not identify how gradual a real transition would be.

The [independent replay](audit_smoothing.py) uses the two original bends at full precision. It keeps both fixed when switching arithmetic paths. For each pair of mean squares x > y and bound d ≥ 0, it checks √x − √y > d by requiring x−y−d² > 0 and (x−y−d²)² > 4d²y. This avoids rounding a square root near a decision. Direct replay confirmed that smoothing changed at least one cell in each example and preserved both rankings on both paths.

## How the bounds were checked

For mask m, frost f and bend t, the law is 0.09 + m[A f + (B−A) max(f−t,0)] with both slopes in [0.18,0.66]. Dividing the difference in mean squared drift by A² gives a piecewise quadratic in k = B/A−1 and v = kt. Each interval between observed frost levels gives two triangles in this plane. We optimized on the closed triangles, including their interiors. The signs determine the RMS ordering. A single reversing law at all 16 sites is sufficient. Positive minima also cover different fixed laws per site because the squared gaps average with positive scale factors.

We reconstructed the original coverage and base scores and checked the constant-slope identities. An ascending sweep updated affected storm rows together at each tied event. An independent descending sweep accumulated ordered cell products at the lesser of the two frost levels. The polynomials agreed exactly on every interval after converting the binary inputs to rational numbers. A second optimizer eliminated t first. Direct response replay verified the witnesses, with cross-path RMS agreement within 10⁻¹².

Run `python spill/test_triangle.py`, `python spill/test_hinge.py` and `python spill/test_hinge_report.py` for invented controls. Run `python spill/report_hinge.py` to reproduce the table and `python spill/audit_hinge.py` for the independent check. Run `python spill/audit_smoothing.py` to check the post hoc bound and `python spill/hinge_figure.py` to regenerate the [comparison figure](hinge.svg).

These are retrospective bounds at fixed coverage. We did not alter either fit, measure a real material, test a held-out storm, assess shading normals or establish that players can see these differences.
