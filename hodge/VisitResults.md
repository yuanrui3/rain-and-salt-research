# Saving an intermediate observation changed the later stamp

In this synthetic replay the **physical trajectory was identical** at each shared visit. Changing only the second recording from three to seven seconds changed the signed normal response reconstructed at eight seconds. The decoded normals changed on both the omission and stamped branches. At fourteen seconds the source had cleared completely, yet two compression rules still displayed a difference between branches.

[Protocol before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/887d5d1816c4d32f3ab9b17d8f7b649fb222b7ed/hodge/VisitPlan.md) · [All measurements](visit.txt) · [Independent check](visit_verify.py)

![Error and schedule dependence of the analytic stamp response](visit.svg)

## What changed

At each observation we encoded the two branches separately. Commit saves the difference from its own decoded predictor and updates that predictor. Preview displays the same second observation and discards its update. Independent stores each field directly. Clear follows Commit except when the current field is exactly vertical everywhere. Then a one-byte tag resets the field and predictor.

At eight seconds, the primary analytic comparison gave a **schedule gap of 0.0015657** for Commit. The separate gaps on the omission and stamp branches were 0.00067574 and 0.0014583. Independent and Preview had zero gap on both branches. This meets the planned criterion for detecting schedule dependence. Commit still had smaller response error than Independent and Preview on both schedules. Committing closer to the measurement gave a smaller error here, but two schedules cannot establish a general timing rule.

At fourteen seconds the true response was zero. Preview gave the same spurious response on both schedules, with RMS length 0.0046571. Agreement alone would have missed it. Clear returned exactly to zero, while retaining the eight-second schedule dependence. Independent also returned to zero. The two fitted materials showed the same pattern. Their uncompressed outputs are their own references.

## Measurements

Each response is the stamped normal minus the omitted normal at 221 registered sites. Early and Late columns give RMS distance from the uncompressed response. To measure the gap we subtract the two decoded response vectors at each site, then take the RMS of their lengths after subtraction. All entries below are multiplied by 1,000. A printed zero is exact.

| Material | Rule | 8 s Early | 8 s Late | 8 s gap | 14 s Early | 14 s Late | 14 s gap |
|---|---|---:|---:|---:|---:|---:|---:|
| analytic | Independent | 4.3329 | 4.3329 | 0 | 0 | 0 | 0 |
| analytic | Commit | 1.5435 | 0.16822 | 1.5657 | 4.4277 | 4.3266 | 4.1706 |
| analytic | Preview | 2.3731 | 2.3731 | 0 | 4.6571 | 4.6571 | 0 |
| analytic | Clear | 1.5435 | 0.16822 | 1.5657 | 0 | 0 | 0 |
| table | Independent | 4.3745 | 4.3745 | 0 | 0 | 0 | 0 |
| table | Commit | 1.513 | 0.17232 | 1.5182 | 4.4082 | 4.4024 | 4.1889 |
| table | Preview | 2.456 | 2.456 | 0 | 4.7577 | 4.7577 | 0 |
| table | Clear | 1.513 | 0.17232 | 1.5182 | 0 | 0 | 0 |
| neural | Independent | 4.3551 | 4.3551 | 0 | 0 | 0 | 0 |
| neural | Commit | 1.5249 | 0.16565 | 1.5249 | 4.4085 | 4.3306 | 3.983 |
| neural | Preview | 2.4055 | 2.4055 | 0 | 4.6726 | 4.6726 | 0 |
| neural | Clear | 1.5249 | 0.16565 | 1.5249 | 0 | 0 | 0 |

There was no schedule gap at two seconds. All 48 streams decoded successfully. There were no nonpositive vertical components, singularities, terminal half steps or disagreements between the spatial writers on this replay. The [failed invented control](VisitPlan.md) remains a separate failure. Each branch cost 956 bytes for four records under Independent, Commit or Preview. Clear used 718 bytes per branch because it replaced one 238-byte payload with an empty reset and retained all four tags. These counts exclude the shared decoder and clock.

## Interpretation and reproduction

The [two-site example](VisitExample.md) shows how quantizing the correction to an earlier approximation can leave a residual after the source clears. The [geometric bounds](VisitIdentity.md) explain what agreement can establish. A [fixed-grid calculation](VisitLattice.md) identifies conditions for exact agreement using integer prediction. These mathematical controls do not identify a unique cause at each site in the replay.

Run `python hodge/visit_score.py`, `python hodge/visit_verify.py`, `python hodge/visit_table.py` and `python hodge/visit_figure.py` from the repository root. The verifier reconstructs the measurements from the writer's emitted bytes and checks the archived scores. The archive lists branch byte counts, terminal half steps and disagreements, then each view's endpoint error, response error, common error, reconstructed response magnitude and nonpositive count. Drift rows list omission, stamp and response gaps in that order. The primary pass means that schedule dependence was detected.

This is one previously inspected synthetic trajectory. It measures vector errors in a predictive codec, with no human visibility test, weather feedback or real gameplay measurement.
