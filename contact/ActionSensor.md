# When neither candidate explains the reading

The [common-target test](ActionTarget.md) gave both predictors the correct observation model. What happens when we also ask the neural material to predict which readings each candidate could generate?

Keep the analytic material as the source of all observations and true effects. A candidate supports a triple if each byte lies within two codes of its prediction. Under uniform independent errors, supported candidates have equal likelihood. If neither neural candidate supports the reading, we revert to equal prior weights. With a tied decision we count half a classification error. These are counts over both possible generating states and all 125 noise triples per assignment.

| Phase | Only correct supported | Only wrong supported | Both | Neither | Analytic error | Neural error |
|---|---:|---:|---:|---:|---:|---:|
| 142 | 8,493,185 | 1,626 | 9,370 | 919,819 | 0.0587% | 4.9472% |
| 251 | 8,539,640 | 1,849 | 10,608 | 871,903 | 0.0679% | 4.7019% |

The neural likelihood ruled out both candidates on 9.76% and 9.25% of readings. With the equal-weight fallback, these readings accounted for 92.1% to 99.5% of total squared error when the neural material supplied both the likelihood and predicted effects.

## Crossing the observation and response models

At phase 142, adding eight levels gave these mean squared errors for the change in roughness.

| Likelihood | Analytic effects | Neural effects |
|---|---:|---:|
| Analytic | 1.778 × 10⁻⁷ | 1.136 × 10⁻⁶ |
| Neural | 6.848 × 10⁻⁵ | 6.928 × 10⁻⁵ |

Across both phases, four actions and three channels, changing just the likelihood cost more than changing just the effects in every comparison. Switching both never reduced loss relative to either single switch. For level, changing only the effects made no difference because the two materials apply the same level update. The interaction took both signs for material effects.

The [fallback test](ActionFallback.md) checks how much of this difference is attributable to the decision after both candidates are ruled out. None of these support frequencies is a measured camera statistic.

[Plan](ActionSensorPlan.md) · [Box intersections](action_sensor.py) · [Independent enumeration](test_action_sensor.py) · [Scores](action-sensor-checked.txt)

Use A for analytic and N for neural, likelihood first. After phase and task the three signs compare NA to AN, NN to AN and NN to NA. Next come AA, AN, NA, NN, the two single changes in likelihood then response, and the interaction NN − NA − AN + AA. Final columns give contributions to NN in the support categories above.
