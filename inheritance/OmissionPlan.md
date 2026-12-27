# Could a few storm pairs account for the repair result?

This is a retrospective sensitivity analysis of the [repair comparison](Results.md). The mean errors, signed second moments, pair counts and decision are known. Use only [the printed summaries](results.txt). No new data, replays, refits, revised decision rules or assumptions about which pairs tied across settings. The [earlier concentration study](../penalties/Concentration.md) concerns a different intervention and outcome.

## Two comparisons

For each setting and schedule, let P, S and C be the signed thickness contrast errors after repairing only the suffix (CF), only the prefix (FC) and neither (CC). Check both requirements for the prefix repair separately.

* Savings over no repair use the pairwise difference |C| − |S|.
* Advantage over repairing the suffix uses |P| − |S|.

A strict difference exceeds τ = 10⁻⁹ mm. Keep the hourly settings and 60-second control separate. Analyze both schedules before interpreting equal-weight means. Report all settings, including any failures.

## What can be certified?

1. For each difference, give a lower bound on its mean and upper bound on its second moment from the corresponding absolute means, signed squares and cross terms. Enclose each printed value by half its last decimal unit. Include an additional sensitivity check allowing an absolute perturbation of 10⁻¹¹ plus 10⁻⁹ relative per printed input. This is a stress allowance, not an empirical estimate of simulator uncertainty.
2. Use the centered subset inequality to find the largest number of arbitrary whole-pair omissions for which these two moment bounds still certify a retained mean above τ. Also report the joint certificate across the three hourly settings and both schedules. Use exact rational inequalities. Do not infer failure at the next count.
3. For the advantage over the suffix, also use the recorded counts of wins, losses and ties. Within the strict wins, report a lower bound on the reciprocal sum of squared shares of total positive advantage. Bound the largest fraction that any one or any five of those winners can account for. Include the maximum contribution of numerical ties in either direction. These are concentration measures of the fixed sample and do not estimate the number of independent observations.
4. Without reading outcomes again, validate the formulas on small invented signed arrays by enumerating all subsets. Include opposite signs, nonzero interactions, uniform differences, negative means, one dominant contributor, exact ties and values on the decision margin. Independently cross-check the reported omission certificates by comparing the minimum possible sum of squares at the failure boundary. Keep all negative and inconclusive results.
