# Does a matched loss identify decision quality?

Use only invented probability tables for three equally weighted feasible destinations A, B, C. The two histories have independent reference probabilities. Within a history the two schedules share one reference. Predict the reference on every cell except the positive history on the split schedule. All values below are in sixteenths.

| Vector | A | B | C |
|---|---:|---:|---:|
| Negative reference | 1 | 1 | 1 |
| Positive reference | 12 | 2 | 7 |
| Positive split X | 11 | 7 | 3 |
| Positive split Y | 7 | 3 | 11 |

Test the complete joint distribution of the three squared losses in scope/Plan.md over destinations, the four squared orthogonal components, mean absolute errors, bias and marginal distribution of split probabilities. Test whether these summaries can agree while maximizing predicted utility under the existing symmetric rule over A, B, C and home gives a different reference expected utility. Include a wrong comparison that relabels both the predictions and references together and check a simultaneous permutation preserves utility. Give the cost of putting a wrong vector back under the same complete set of labels. Derive conditions for two versus three groups with distinct reference values. State all limits including binary scoring. No model fitting, menu selection from records, empirical frequencies or change to the locked objective.
