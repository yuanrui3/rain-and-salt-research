# What does a matched time-skip test add?

**The rule for composing updates with an ordered action sequence already exists.** [4DGS-JEPA, equation 24](https://arxiv.org/html/2609.25036v1) compares a direct prediction to successive predictions that receive the corresponding parts of the action sequence. Its authors also apply consistency to decoded geometry. In version 1 they leave evaluation in action-conditioned environments and appearance-sensitive prediction open. This is a direct precedent for the rule in our paper.

Our proposed experiment asks a narrower question. Can a model recover the effect of a particular event at the same surface locations when the simulation advances in one call or several? For example, hold a wash fixed and omit a stamp. Compare those two histories at both update schedules. A model could be consistent across schedules while forgetting the stamp. A model could also predict the right difference while leaving too much water on both surfaces.

## Selected primary work and implications

The [surface memory comparison](Flow.md) examines physical storage, stochastic aging and learned appearance. The [input audit design](../penalties/Inputs.md) applies the resulting matching requirements to the published deterministic schedules.

This is a targeted comparison of methods, including preprints. It cannot establish priority or the absence of a closer result.

| Precedent | What it already covers | Consequence for our test |
|---|---|---|
| [Deep-OSG](https://arxiv.org/abs/2302.03358) and [multiple-timescale runoff prediction, §2.3.2](https://hess.copernicus.org/articles/25/2045/2021/) | Variable-lag composition for autonomous systems and a penalty linking daily runoff to averaged hourly predictions. | Distinguish equal endpoints on a fixed input path from agreement of averages across resolutions. |
| [Semigroup-JEPA, Appendix D.4](https://arxiv.org/html/2609.10464v1) | Varies the gravity input while retaining the same trajectory as a reference. | Testing reliance on a supplied variable is distinct from changing the physical history in the reference as well. Our weather-order test uses different reference trajectories and holds each one fixed across schedules. |
| [WorldSimProbe, Tasks 4 and 5](https://arxiv.org/html/2608.09298v1) | Tests unsupported interaction in no-contact cases and how objects respond to manipulation. | An omission control is essential. Our prescribed stamp only tests the response after an imposed change. It cannot establish whether contact occurred, or whether a model could predict release or subsequent surface recovery. |
| [TE-CDE](https://arxiv.org/abs/2206.08311) and [VegSim](https://arxiv.org/abs/2606.21961) | Continuous-time counterfactual modeling with irregular observations and latent vegetation forecasts under alternative weather. | Preserve times, forcing and interventions. A new observation must not silently become a new input event. |
| [Counterfactual Quotient Models](https://arxiv.org/html/2608.22092v1) and [OneWorld](https://arxiv.org/html/2609.30946v1) | Synchronized action branches can isolate differences. Multiple predicted branches can also be checked for compatibility with one physical mechanism. | Compare signed responses at matched positions. Retain absolute state errors because a shared bias cancels in the difference. |
| [Chen et al., γ-ton tracing](https://faculty.cc.gatech.edu/~jarek/graphics/papers/15WeatheringChen.pdf) and [Cordonnier et al., evolving snow](https://onlinelibrary.wiley.com/doi/10.1111/cgf.13379) | Cumulative weathering changes materials and geometry. Snow simulation already combines wind, temperature, melt and ski tracks. | Include a physical state baseline with the same action history. Persistent tracks by themselves establish no learning benefit. |
| [Neural Differential Appearance Equations](https://arxiv.org/html/2410.07128v1) | A neural differential equation learns evolving appearance statistics from an exemplar. Its relightable variant includes directional roughness and normals derived from height. | Test physical responses at fixed locations and under unseen lighting. A convincing time sequence alone cannot identify the cause of a change. |
| [MeteoVerse](https://arxiv.org/abs/2609.36810) and [muSync-GS](https://arxiv.org/abs/2608.04412) | Weather transitions can guide video. A precipitation-derived condition can drive road appearance and tire friction together. | Separate visual weather control from tests of the ordered path after two histories return to the same weather. |
| [PlayGen2](https://arxiv.org/abs/2611.07867) and [PlayRender](https://arxiv.org/abs/2611.38025) | Persistent 3D state can be separated from rendering. Engine geometry and contact can guide a streaming renderer. | Hold geometry, collisions and support fixed by the engine when testing a learned shading correction. |

## One error can enter both penalties

Let h be −1 or +1 for two matched histories and s be −1 or +1 for a single or subdivided advance. For one channel at one location, subtract the reference for history h from the corresponding prediction. The reference must be the same for both schedules. The four residuals have the exact expansion

    e(h,s) = B + h H + s S + h s I

B is mean error. H is half the average error in the signed history difference. S is half the average change with schedule. I is one quarter of the change in the history difference across schedules. Each coefficient is the mean of the residuals multiplied by its corresponding sign pattern. Those four patterns are orthogonal over the equally weighted cells.

| Squared loss | Exact value |
|---|---|
| Endpoint error averaged over four cells | B² + H² + S² + I² |
| Error in the signed history difference averaged over two schedules | 4(H² + I²) |
| Disagreement across schedules averaged over two histories | 4(S² + I²) |

Weighting the last two losses by u and v gives coefficients 1, 1 + 4u, 1 + 4v and 1 + 4u + 4v. With both weights set to one, a pure interaction error costs nine times as much as an equally large common bias. The two penalties therefore overlap. This algebra applies to squared errors on the same four equally weighted observations. It does not convert the paper's reported absolute errors, angles or means over different visible subsets.

[Exact checks](results.txt) cover all 81 residual patterns with entries in {−1, 0, 1}, each with a zero and a nonzero target effect. In a separate negative control, adding one to both split-schedule targets and predicting them exactly gave zero endpoint error and unit schedule disagreement. We must therefore use one independent physical reference for both schedules and report solver sensitivity separately. Run `python -B scope/check.py` with Python 3.12 from the repository root. The [design](Plan.md) and [code](check.py) use no fitted data.

## What would support a stronger claim?

Retain endpoint supervision throughout a four-way comparison of neither extra penalty, each alone and both together. Match architectures, training data, compute and tuning effort. Report the four error components as diagnostics alongside physical and material errors. If attribution to the interaction matters, vary its coefficient alone while holding the other three fixed. The arithmetic examples do not select training weights.

For dynamics, hold the renderer fixed and compare with the physical solver. For shading, hold state fixed and include the [fitted table](../lookup/README.md). Report [unequal film coverage](../contact/README.md) separately and count stale effects after removal. If the combined objective improves consistency while losing the action response, the joint claim fails. If a physical update or the fitted table matches the corresponding learned component at equal or lower cost, there is no demonstrated reason to prefer that learned component. The existing synthetic studies have yet to establish an advantage on independent registered observations.
