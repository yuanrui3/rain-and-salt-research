# The fallback ranking depends on how the readings move together

Under independent errors, choosing the nearest allowed box gave fewer classification errors than choosing the nearest center on [unsupported triples](ActionFallback.md). The difference averaged **8.09 errors per million** across both phases. Using the same noise at every reading increased the advantage to 133.97 per million. Both use uniform noise on the same five values at each reading.

Other ways of coupling the readings reverse that ordering. Draw the first error uniformly from −2 through 2. Use one permutation of those values for the next error and another for the last. Keep the same rule across phases, sites and candidate worlds. Of the 14,400 permutation pairs, nearest center won 8,070, tied 58 and lost 6,272. Averaging signed differences answers a different question from counting wins. The independent average weights the size of each difference too.

For example, take the five possible triples below with equal probability.

| First | Second | Third |
|---:|---:|---:|
| −2 | 2 | 0 |
| −1 | −2 | 1 |
| 0 | −1 | 2 |
| 1 | 1 | −2 |
| 2 | 0 | −1 |

This gives the minimum signed difference, −248/1,507,840. The maximum is 780/1,507,840. All twelve action and channel combinations also admit both signs, each optimized separately. These counts describe a finite family of synthetic distributions. They have no interpretation as frequencies of camera behavior.

[Plan](ActionDependencePlan.md) · [Enumeration](action_dependence.py) · [Independent subset optimization and replay](test_action_dependence.py) · [Scores](action-dependence.txt)

Score rows list independent, shared, minimum and maximum differences followed by counts below, at and above zero. Positive favors nearest box. Witness rows encode both permutations with indices 0 to 4, corresponding to errors −2 to 2. Offset rows use signed error values and report twice the two classification mistake counts, with half credit for a tie.

The [joint distribution test](ActionJoint.md) asks what happens if every pair of errors must also be independent.
