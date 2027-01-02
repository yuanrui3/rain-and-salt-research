# Did both filters flag the same clear images?

After the glass clears, one filter flags the first image and the other flags the second. Each has one false alarm in two checks. They disagree on **both** images.

The [paired replay diagnostic](recovery_words.py) keeps those results together as (10, 01). Each digit records one decision in capture order, with 1 for an alarm. A score of exactly one half counts as an alarm. The two entries in the pair correspond to the candidate and comparator on the same event. This secondary summary preserves the [original scores](ReviewScore.md).

## Why a paired table matters

Consider two invented sets of two events. Each method gives 00 once and 11 once in each set. Keeping only the two separate histograms loses the following distinction.

| Event pairs | Images where decisions agree | Events where both methods alarm twice |
|---|---:|---:|
| (00, 00) and (11, 11) | 4 of 4 | 1 of 2 |
| (00, 11) and (11, 00) | 0 of 4 | 0 of 2 |

This complements the [probability example](../vision-memory/JointRecovery.md) where equal marginal alarm rates hid a difference in repeated alarms within one method. Here even complete separate histograms can hide differences between methods on the same event.

## Check the clock before counting

The number of observations in two seconds can vary. In the standard fixture the glass clears at 6.025 seconds. The 6-second exposure ends before clearance, leaving two checks at 7 and 8 seconds. Moving that exposure to 6.036–6.040 seconds adds a third check. Its label changes accordingly. An exposure straddling clearance instead leaves the sequence unresolved.

The [first plan](RecoveryWordsPlan.md) varied both five-bit prediction vectors exhaustively. For two retained positions, fixing a pair of sequences leaves six unconstrained bits, hence 64 assignments per cell. For three retained positions four bits remain, hence 16. We checked the corresponding slots directly.

| Synthetic schedule | Assignments | Distinct paired cells | Assignments in each cell |
|---|---:|---:|---:|
| Two observations | 1,024 | 16 | 64 |
| Three observations | 1,024 | 64 | 16 |

On the known 7,776 review schedules, 720 produced (10, 01) and 7,056 were unresolved. These are regression checks against the earlier [missing-clock result](ReviewScore.md). The diagnostic kept each set of censoring reasons together, never filling an unknown with a zero. Tests also cover single-use prediction streams, reordered reviews, replacement of an image at the same tick and values on both sides of the threshold.

## Counting the right events

An input list can have the expected length and the expected number of scored events while silently replacing an entire recording. The [follow-up plan](RecoveryBatchPlan.md) fixes three synthetic sources with identical local camera keys. Two distinct recordings yield (10, 01) and (01, 10). A blade dispute leaves the third unresolved. The first two belong to one component and the third to another.

Among all 27 ordered lists of three packets drawn with replacement, 12 had the expected two scored events. There are three possible positions for the unresolved recording and two choices for each other position. **Six of those twelve lists substituted a duplicate for a missing recording.** Checking the sealed roster admitted only the six permutations of all three originals. The component with no scored event remained visible. We separately verified that two distinct sources with identical outcomes both counted.

The [batch check](recovery_batch.py) cannot authenticate provenance. When every local key matched, copying the first recording's inputs and consistently renaming all its receipts to the second source gave exactly the same input as two sources that genuinely agreed. A false roster or an undisclosed shared drive also defeats the independence assumption. These counts describe constructed inputs, with no estimate of error prevalence.

## Using the diagnostic offline

1. Seal the source, component, segment, complete schedule, keys, clearance interval, observation end and exposure bounds for each event independently. This adapter expects one transition per segment. Establish [recording groups](Component.md) separately and keep linked drives and storms together.
2. For each event supply two blinded panels and two forecast tables to `batch(windows, packets)`. Each panel row holds a capture and a review. Each forecast row holds a component, source, full key and score, with an explicit missing score on a nonready input. Keep these identifiers in the evaluator only.
3. Use the returned event records privately to inspect the original scores and reasons. Within each component report the event count, the paired table by sequence length and the counts of unresolved reason sets. A malformed packet stops the batch. Keep the failed inventory for review. The lower-level `tally` alone assumes roster completeness.

Run `python3 -IB test_recovery_words.py` and `python3 -IB test_recovery_batch.py` here. Both use invented inputs. The number of alarms cannot establish elapsed obstruction time. These tests use no real recording or inference from a driving model and do not change the [field evaluation](Protocol.md).
