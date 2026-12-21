# Exact endpoints, less accurate changes at 14 sites

Correcting a normal that was known to be vertical reduced error in the stamp response by **19.70% across the field**. At **14 of the 30 sites** where only one branch was flagged, however, it made the response less accurate. All 30 sites had lower endpoint error. These are measurements of the same synthetic stamp at eight seconds, using the analytic material, the Early schedule and the Commit rule.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/98bd4da632a31ed94562597486390883f0e7a8d3/hodge/PolePlan.md) · [All 96 comparisons](pole.txt) · [Primary site values](pole_sites.txt) · [Independent audit](pole_verify.py)

![Spatial distribution of local reversals and errors on all single flags](pole_sites.svg)

## What changed

The source has two histories, one with a stamp and one without. A flag means the original normal on that branch was exactly (0, 0, 1). The corrected display restores these normals after decoding. The raw and corrected displays have identical predictors. The raw display also matched a control that read the flags and ignored them.

Endpoint error is the RMS distance of each decoded normal from its own original, taken over both branches. Response error measures the difference between two **changes**. Subtract the unstamped normal from the stamped one, then compare this vector before and after compression. For each error, take Euclidean lengths and report the root mean square over registered sites.

The first reversal was site **70** at (−3, −1), numbering from zero. Endpoint error fell from 0.0016438 to 0.0016077, while response error rose from 0.0020892 to 0.0022737. Some of the original errors had cancelled when we subtracted one branch from the other. An exact correction on just one branch removed that cancellation.

## Why the overall error fell

Across all 221 sites, endpoint RMS dropped from 0.0011209 to 0.00089233 and response RMS from 0.0015435 to 0.0012393. To account for the change, sum the difference in squared response errors within each group and divide each sum by 221.

- **72 sites with both flags** accounted for 97.81% of the total reduction in mean squared response error. Every one of these sites was restored exactly.
- **30 sites with only the unstamped branch flagged** contributed the rest. The 16 improvements outweighed the 14 reversals in squared error. No site had only the stamped branch flagged.
- **119 sites with neither flag** were unchanged.

## Eight-second comparisons

The two schedules recorded the intermediate observation at three seconds (Early) or seven (Late). Independent stores each field directly. Commit updates the predictor on every visit. Preview discards the second predictor update. Clear resets the predictor when an entire input field is vertical. These rules are fixed before the local display correction.

Reversals count sites where endpoint error fell and response error rose among sites with exactly one flag. The error columns show full-field response RMS multiplied by 1,000. Each fitted material is compared to its own uncompressed output.

| Material | Rule | Early reversals | Early raw | Early corrected | Late reversals | Late raw | Late corrected |
|---|---|---:|---:|---:|---:|---:|---:|
| analytic | Independent | 13/30 | 4.3329 | 3.3855 | 13/30 | 4.3329 | 3.3855 |
| analytic | Commit | 14/30 | 1.5435 | 1.2393 | 13/30 | 0.16822 | 0.1422 |
| analytic | Preview | 15/30 | 2.3731 | 1.9237 | 15/30 | 2.3731 | 1.9237 |
| analytic | Clear | 14/30 | 1.5435 | 1.2393 | 13/30 | 0.16822 | 0.1422 |
| table | Independent | 10/30 | 4.3745 | 3.445 | 10/30 | 4.3745 | 3.445 |
| table | Commit | 14/30 | 1.513 | 1.2063 | 13/30 | 0.17232 | 0.13435 |
| table | Preview | 11/30 | 2.456 | 2.0746 | 11/30 | 2.456 | 2.0746 |
| table | Clear | 14/30 | 1.513 | 1.2063 | 13/30 | 0.17232 | 0.13435 |
| neural | Independent | 10/30 | 4.3551 | 3.4117 | 10/30 | 4.3551 | 3.4117 |
| neural | Commit | 14/30 | 1.5249 | 1.2291 | 10/30 | 0.16565 | 0.13315 |
| neural | Preview | 14/30 | 2.4055 | 1.9445 | 14/30 | 2.4055 | 1.9445 |
| neural | Clear | 14/30 | 1.5249 | 1.2291 | 10/30 | 0.16565 | 0.13315 |

At two seconds every raw response and corrected response was zero. At three and seven seconds each comparison had lower field-wide response error after correction, with 9 to 17 local reversals at three seconds and 10 to 15 at seven. At fourteen seconds 12 comparisons already had zero response error and correction cleared the remaining 12. These are repeated measurements of one trajectory. Several rules have identical outputs at particular visits.

## Cost, checks and scope

The flags add 28 bytes at each of four observations per branch, including padding and resets. This raises the per-branch stream size from 956 to 1,068 bytes, or from 718 to 830 for Clear. Ignoring the flags costs the same as using them. The experiment did not compare using the extra bits for finer quantization.

All 48 streams passed replication. The independent check reconstructed the flags by scalar tests, checked the bytes and recovered the change in squared error from the [cross term](PoleWitness.md). There were no invalid reconstructions or nonpositive vertical components. These observations do not establish human visibility, frequency in other scenes or improvements in a game engine.

Run `python hodge/pole_score.py` for the full archive and `python hodge/pole_verify.py` for its audit. Each cell lists raw and corrected endpoint RMS, raw and corrected response RMS, the one-flag count, reversals and the first reversal index (−1 for none). Each part lists total, better, tied, worse, reversals and the signed change in mean squared response error. Empty parts contribute zero. The archive uses unscaled values. Run `python hodge/pole_sites.py`, `python hodge/pole_figure.py` and `python hodge/pole_table.py` for the site data, diagram and table.

A separate [geometric calculation](PoleRadius.md) asks how accurately a decoder can recover the response if it is told the original normal lies on a particular arc. This additional information was unavailable in the stamp comparison.
