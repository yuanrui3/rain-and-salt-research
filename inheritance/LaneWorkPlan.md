# Does a smaller fixed group recover any of the frozen update saving?

Retrospective scheduling diagnostic. The [product replay](FrozenProduct.md) already established a saving in active state updates but none in one fully padded batch. Use its unchanged 164 training pairs, both orders, both schedules and five intervals. Reuse the per-lane product decisions, with no new solver or material outcomes. Compare to the uniform 1,800-second recurrence on identical events. Check aggregate active and full padded totals against the prior report.

Use 32 slots per group as the primary constructed configuration. Also report 8, 16 and 64 for sensitivity. Keep each interval, schedule and order separate. Pay for a complete group even at the tail, charging width times its largest lane cost. Compare three schedules for both methods.

1. Keep the supplied lane order throughout.
2. For each interval sort lanes by decreasing duration, breaking ties by increasing original lane number. Both methods use the same permutation.
3. Sort separately for each method by decreasing required updates, breaking ties by increasing original lane number. This uses only work known at interval start. Treat the count as an ideal packing bound ignoring sorting and movement. Prove it by counting the groups required at each integer step level, and check equality against that lower bound.

For each configuration report the two padded totals and their difference. Verify per-lane costs with a separate calculation from each starting heat, rate and duration. Check exact lane restoration after each permutation. Count all 3,280 lane intervals even if a duration is zero. Do not regroup across events, schedules or orders. Do not remove unchanged lanes from the accounting.

Report the maximum *additional* overhead per lane interval that would consume the saving in equivalent padded update units (difference divided by 3,280). For separately sorted product also compare to duration-sorted uniform. Treat a nonpositive margin as failure to save. Check whether duration sorting alone minimizes padding for each method. Preserve all failures. No hardware timing, energy, scheduling recommendation or claim of numerical equivalence on new inputs.
