# O1w · Can history tell which cause persists?

Frozen synthetic design, January 1, 2027. This is a counterexample about what a particular observation contains. The labels below are invented. The construction uses no road records, recorded model output or actual clearance labels. O1 and its eligibility rules stay unchanged.

## Paired environments

Every half second a detector reports one bit Y = X OR G. X is a simulated glass obstruction and G is another visible disturbance such as glare. Both are independent stationary binary processes with prevalence 1/4. In A, X has onset probability 1/12 and clearance probability 1/4 per step and G is iid. In B exchange their laws. In C both are iid. The names illustrate a possible ambiguity, without assigning real frequencies to either cause.

Use exact probabilities, no fitted hyperparameters or samples. Show that the entire observable sequence distribution is invariant to the swap. Test the stronger prediction that calibrated current is minimax for Brier loss over A and B among predictors using any finite history of Y. The conjecture comes from opposite deviations of the two conditional means around 4/7 for a positive observation. Give a proof or report failure. Restrict this claim to unconditional stationary risk. No guarantee about recovery, arbitrary processes or richer inputs.

## Frozen comparisons

Use the same four-bit word ending now in each arm. Estimate current X. Compare the following rules in each environment.

1. Calibrated current, 4/7 if Y is one and zero otherwise.
2. Persistence, the same mapping of the immediately preceding observation.
3. Exact conditional probability in A given current and the count of positive observations in the preceding three samples.
4. Exact conditional probability in A given the ordered word.
5. Rule 4 with just the three past bits reversed at evaluation.
6. Environment-specific ordered conditional probability, for diagnosis only.

Freeze rules 1–5 across all environments. No predictor receives a clearance time, true state, future, or case membership. Rule 6 explicitly knows the generating law. In C only the recalibrated ordered oracle is expected to equal current exactly. Do not assume misspecified frozen history equals current in C.

Report exact stationary Brier loss, misses conditional on X=1 and false alarms conditional on X=0. Call probabilities at least 1/2 positive, including ties. Report four false alarm probabilities separately at 0, 0.5, 1 and 1.5 s and their unweighted average conditional on X at step −1 being one and X at steps 0 through 3 all zero. Report event mass by environment. This conditioning selects a clear interval solely for evaluation. Keep all histories, including paths with repeated glare. Do not compare recovery as if the event mix were unchanged after the swap.

## Checks before interpretation

Enumerate all 16 observed words and all hidden paths with rational arithmetic. Independently reconstruct scores via a different factorization, including the recovery denominator. Check unit mass, positive support, identical word masses in A and B, current calibration, and the iid null. Fail closed on any mismatch. Preserve ties, reversals and any failure of ordered history to improve on count. A sweep over 16 words is insufficient for the general minimax claim. Derive that result separately. Do not apply the theorem to video embeddings, safety, road friction, actual lane accuracy or model behavior.
