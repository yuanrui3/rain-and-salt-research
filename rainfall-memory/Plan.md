# Can the most recent rainfall dose account for the measured surface relief?

**Input amendment.** After an identifier mismatch, the [version 1 spelling table](Identifiers.md) records the first failed check and the only change to the [original plan](https://github.com/yuanrui3/rain-and-salt-research/blob/a40397786ff9490194ae95df0c5c58e576d56160/rainfall-memory/Plan.md). The calculation and failure rules below remain in force.

A landscape simulator could reset the relief of each patch to a fixed response after a rain event of a given size. We ask how well even a generous version of that rule could fit a laboratory archive where the **last five rain events all delivered 20 mm**. Each combination of texture and preparation gets up to three freely fitted predictions, one for each possible tray. A different prediction can be selected on every observation. There is no test of forecasting accuracy here.

This is a retrospective descriptive analysis. The published trends, experiment design, dose file and header were known before this plan. Publish the plan and invented checks before examining the geometry columns. Keep the earlier pond, film and [soil colour](../soil-colour/Results.md) studies unchanged.

## What can be identified?

[Herodowicz-Mleczak and colleagues](https://doi.org/10.1029/2022EA002642) prepared three textures at three initial roughness levels in triplicate. Their methods describe repeated exposure at 16 mm/h on a 3° slope, with drying between events. They measured surface topography by photogrammetry. Height standard deviation (HSD) is in millimetres. T3D is the ratio of actual to projected surface area. These quantities describe relief. Neither directly measures shading normals or optical roughness.

The [Zenodo archive, version 1](https://doi.org/10.5281/zenodo.7074990) by Herodowicz-Mleczak et al. (2022, CC BY 4.0) provides event numbers and both quantities. Its catalogue and metadata PDF do not define the columns `rep` or `roughness_rep`. We therefore cannot justify linking rows by tray or assuming their multiplicities correspond to the three physical preparations. Repeated wavelengths and orientations give no additional terrain samples. This motivates two levels of analysis.

* **Primary.** For each texture and initial preparation, pool all recorded HSD values for events 4–8. Fit three fixed numbers. Minimize the worst distance to the nearest number. A prediction can go unused or stand for any number of records. Report the same calculation for T3D separately.
* **Conditional.** Suppose each visit represents all three trays, with one reported pair of measurements per tray. Ignore identities and repeat counts. What does the extra coverage requirement cost? Can one common matching attain each channel's separate optimum? Keep this result conditional even if every visit has three distinct pairs.

A zero primary radius means the data can be covered exactly at the recorded precision. A positive radius gives the smallest uniform discrepancy needed for the fixed rule, including any rounding or measurement error. With an unknown absolute allowance e per record only max(0, radius − e) remains as a guaranteed discrepancy. Report every group and both zeros and failures. Do not set a significance threshold without an independent repeatability estimate.

## Selection and failure rules

Use only the files of the cited version. Verify catalogue lengths and checksums before analysis. The 140-byte dose file fixes event numbers 4, 5, 6, 7 and 8 at cumulative doses 37.5, 57.5, 77.5, 97.5 and 117.5 mm. Read `soils_measurements.csv` (108,516,576 bytes, catalogue MD5 `14034c926bd149aa94c6bdda3467a048`) with its published header. Require unambiguous integer events and exactly the texture groups L, LS and SL and preparations R1, R2 and R3 for the five selected events. Accept the corresponding English texture names. Read base-ten values exactly. Require finite HSD ≥ 0 and T3D ≥ 1. Retain every distinct **pair** within each of the 45 cells and collapse only exact duplicates. Each cell must have one to three distinct pairs. Do not average the spectra, round close values, drop outliers or treat a missing value as zero.

If these conditions fail, withhold all numerical results, report the failed structural check and review the metadata before any amended analysis. Check the whole input before scoring. Report the distribution of distinct pair counts and the original selected row count solely for auditing. Do not redistribute third-party observations.

## Calculation and independent checks

**Free choice.** Sort distinct scalar values. For each quadruple compute the smallest consecutive gap. Let d be the largest such gap, or zero with fewer than four values. The optimal radius is d/2. With a smaller radius no interval could cover two members of an attaining quadruple. For the reverse bound, start a closed interval of length d at the smallest uncovered value and repeat. If four intervals were needed, their left endpoints would form a quadruple with all gaps larger than d. Save a four-value witness when d is positive and verify the constructed cover. Compare against all contiguous partitions into at most three blocks. Any ordered triple of centers assigns nearest points in contiguous blocks with consistent tie breaking.

**Full coverage.** At each visit assign the three fixed predictions to recorded pairs so every distinct pair is represented. Enumerate all surjective assignments. For example, when there are two pairs either one can occur twice. Fix the first visit's ordering up to an overall relabeling, retaining both possible multiplicities. Across visits take the midpoint of each assigned coordinate's extremes. The required radius for that coordinate is half the widest assigned range.

Minimize HSD radius first and T3D radius second, then reverse the priorities. Report both pairs of radii in native units. They agree after restoring channel order exactly when one assignment achieves both scalar minima. Reconstruct both witnesses. Check each scalar minimum independently using [sorted triplets](bounds.py) for every possible multiplicity. Sorted matching is optimal for scalar worst error because any feasible matching forces corresponding order statistics to lie within that error. Taking midpoints of the rank extrema achieves the bound. Each conditional radius must be at least its free counterpart.

**Invented example.** Use five visits with two possible triples, (1,1), (11,2), (21,3) and (1,3), (11,2), (21,1). Use the second triple only at the middle visit. The unordered values in each channel never change. Both scalar minima are zero. But a perfect height match needs an area-ratio error of 1, and a perfect area-ratio match needs a height error of 10. The [tests](test_triplets.py) also cover ties, repeated rows, missing pairs, rescaling and direct assignment checks.

## Limits

The treatments share a sequence. Elapsed time, event count and cumulative dose vary together. Reporting a discrepancy cannot distinguish these explanations, establish a causal order effect or isolate the true moisture state. An accumulator or event counter could distinguish all five visits. This test cannot show that a learned model is necessary or that a game shader looks more realistic.
