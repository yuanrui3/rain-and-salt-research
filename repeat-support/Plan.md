# What does adding temperature buy when only five repeated pairs remain?

**Retrospective design.** In the [original soil study](../soil-colour/Results.md), a separate three-band shape for each exact moisture reading required at most 8.5309% error per band. With temperature added, the upper bound fell to 0.3844%. Yet only ten observations then tested a shared shape, down from 300. Any assignment of the other 669 observations to singleton states fits them perfectly.

We already know these tolerances, the group sizes and the original certificates. We chose this follow-up after seeing those results. Publish the counting rule and tests before computing the new ranks. Keep the original comparison intact.

## What stays fixed

Use the [original source, bands, exact decimals and measurement checks](../soil-colour/Plan.md). Keep each of the 679 records distinct, even when readings coincide. Repeat the original aggregation and require agreement with [the derived products](../soil-colour/products.txt). Require 93, 24, 8 and 2 moisture groups of sizes 2, 3, 4 and 5 respectively, plus 379 singleton groups. Temperature must leave exactly five groups of two records and 669 singletons. Stop on any disagreement.

Every alternative partition must contain exactly five disjoint pairs and 669 singletons. A pair must have equal reported moisture. Pair order, record order in a pair and singleton labels do not matter. Assign a separate spectral shape to each pair and a separate brightness to each record. We count two sets of possible partitions.

1. **Fixed total.** Count every permitted five-pair partition once. This allows both the moisture readings represented by the five pairs and the pairings within them to change.
2. **Fixed count at each moisture reading.** Within each moisture group, keep exactly the number of pairs formed by the measured temperatures. Change which records are paired. This isolates the freedom to pair records after fixing where repeats occurred. It has the same weights as uniformly reassigning that group's multiset of temperature labels. Every pairing receives the same number of assignments of the duplicated and singleton labels.

These sets answer different questions. A group of two with one pair offers no choice in the second set. If the entire second set has just one partition, explicitly call it uninformative. If every partition ties, report that as well. Include the observed partition in both sets. A difference between the two fractions does not by itself separate the effects of selecting groups and arranging pairs.

## Exact score and comparison

For two positive three-band observations x and y, let r be the vector with entries xⱼ/yⱼ. Define R = max(r)/min(r). For tolerance d in [0,1), write h = (1+d)/(1−d). A common shape exists if the ratio of the two brightness factors can lie simultaneously in all three intervals [rⱼ/h, rⱼ h]. Given a ratio in the intersection, the two allowed intervals for each shape element overlap. Thus feasibility is equivalent to R ≤ h². The minimum tolerance is (√R−1)/(√R+1). Because this expression increases with R, use the largest R over the five pairs and compare fractions exactly, without first rounding the tolerance.

For each set, count the partitions whose maximum is **lower than, equal to or higher than** the observed maximum. Report the inclusive fraction at or below the observed maximum and the denominator. Also report the fraction passing the original 5% tolerance. Do not choose a threshold from the ranks. Use no significance cutoff. A small fraction means that few partitions under that particular counting rule fit as tightly. A large fraction means many equally sparse state assignments already suffice.

These are finite descriptive comparisons. Neither set models the weather, the sampling times or the actual distribution of temperature. A rare pairing could arise from temporal proximity or illumination. No exchangeability assumption, forecast, causal attribution, human colour judgment or estimate of a shader parameter follows from this audit.

## Counting and independent checks

At a given threshold draw an edge between eligible records in each moisture group. With at most five records, there are at most two disjoint pairs per group. If m edges remain and degrees are dᵢ, the numbers of ways to choose zero, one and two pairs are

    1, m, m(m−1)/2 − Σᵢ dᵢ(dᵢ−1)/2.

Two distinct edges sharing a record are counted exactly once in the subtraction. For the fixed total, multiply these count polynomials and read the coefficient of degree five. For fixed counts per group, multiply the single coefficient selected in each group. Compute counts below the observed maximum, at or below it, at or below 5% and unrestricted. Subtract nested counts to separate ties.

With no threshold the first set has 5,037,208,102 partitions. This follows from the known sizes alone. There are 233 individual eligible pairs, many of which share a record. The size of the second set depends on the placement of the five pairs. It can be as small as one. Neither count measures the number of independent samples.

For offline verification, keep a histogram of parent sizes, observed pair counts and the numbers of single edges and disjoint edge pairs at the three thresholds. Require that every row can arise from three nested sets of edges on the same vertices. To check polynomial multiplication independently, evaluate each polynomial at an integer larger than 2²³³. Each coefficient counts subsets of at most 233 edges, so reading the fifth base digit after the units digit gives the degree-five coefficient exactly.

Check the [counter](matching.py) on [invented cases](test_matching.py) with `python -B repeat-support/test_matching.py` from the repository root. For the measured analysis, verify all 233 costs using the original two-band cycle products, confirm that the maximum of the five observed costs equals the previously reported joint maximum, and independently enumerate all local partitions. Combine the latter counts with a separate exact computation and verify both denominators against n! / ((n−2k)! 2ᵏ k!) for k pairs in a group of size n. Halt on a mismatch. Retain only derived counts, checks and attribution. Do not redistribute the source table.
