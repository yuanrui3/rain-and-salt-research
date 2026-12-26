# Can a stable pooled ranking hide a reversal on an individual storm?

The [published coverage comparison](Results.md) found larger pooled drift under the higher interaction weight for both material channels, whether the reference or predicted state supplied coverage. A player encounters one storm at a time. Does changing only the source of coverage change which fitted correction gives smaller drift on any one pair?

## Retrospective design

Keep all 164 previously inspected synthetic storm pairs in their original order, both schedules, the four original folds, eight-bit frost, 16 sites and the two archived learned corrections. Use the [original replay](measure.py) unchanged. Do not refit a new model, tune the rules, select a storm or open a new group. Known pooled results and previously reported individual reference comparisons motivate this check. Freeze the rule before tabulating paired transitions.

For each storm pair take the late minus early change in its wet-first minus dry-first response at each site. Compute the root mean square over sites, summing squared vector components before averaging for normals. Subtract the lower-weight RMS from the higher-weight RMS. Use the [original](Plan.md) absolute tolerance of 1e−9. A positive difference above tolerance means the higher weight worsens drift, a negative difference below −1e−9 means improvement, and everything else ties.

Tabulate a three by three count matrix for each channel. Rows use reference coverage and columns use predicted coverage. Report every cell, including ties. The primary question concerns the neural material. Count distinct pairs that move directly from improvement to worsening or vice versa on either channel, counting a pair once even if both channels reverse. Report the overlap and both directional counts per channel. One strict reversal suffices to refute sign preservation on every pair in this finite sample. A tie transition alone does not. Repeat separately for the analytic material as a control.

## Checks

Require each table to total 164. Recover every relevant pooled RMS from the root mean square of the 164 pair scores within 1e−10 of the [archive](results.txt). Verify per-pair RMS by an independent scalar calculation of the difference between the two histories’ schedule changes, within 1e−12 and with identical signs. Check that unchanged masks for both arms in all four cells force unchanged pair scores. Retain the coarse solver as a zero-drift check for both materials and both coverage sources. Stop on failed checks. This study cannot estimate the probability of a visible reversal or its frequency on new storms.
