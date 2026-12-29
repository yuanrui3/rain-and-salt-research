# Does the same defrost command have the same effect after different weather?

[Design](Plan.md) · [Code](contrast.py) · [Full results](results.txt)

A predictor can learn separate average effects of rain order and defrost and still miss their interaction. For every training night we measured the effect of idling with automatic defrost relative to staying parked. We subtracted the effect after cold then rain from the effect after rain then cold. A positive sign means a more positive change in frost intensity in the rain-first history. If both changes are negative, that means less frost removal after rain first.

In the two-second simulation the mean absolute interaction was 0.65503 on the unitless frost scale. Comparing signs to the observed step sensitivity left **486 positive, 22 negative and 4 unresolved**. Nothing was discarded. The 10-second and 60-second simulations had mean absolute interaction errors of 0.03067 and 0.19299 respectively. This tests the combined response over the entire replay. The exports cannot isolate integration error during defrost alone.

[Checking the individual actions](Direction.md) shows why the sign needs care. Changing replay resolution never changed whether idling left less frost than parking in either history. Yet the 60-second replay reversed which history had the larger reduction on 18 of the 486 nights with a resolved positive interaction.

## What reached the material?

We held surface coordinates fixed within a night. The target combines two-second states with an analytic material. Each row measures error in the four-way contrast. Normal error is the length of the difference between two vector contrasts.

| State and material | Roughness error | Normal vector error |
|---|---:|---:|
| Always predict zero interaction | 0.297666 | 0.034571 |
| 2 s, fitted table | 0.000074 | 0.000757 |
| 2 s, neural | 0.000918 | 0.001106 |
| 10 s, neural | 0.014147 | 0.002384 |
| 60 s, neural | 0.087907 | 0.010752 |

With two-second states the table beat the network on both measures. Neural minus table error was 0.000844 for roughness (paired 95% interval 0.000805 to 0.000881) and 0.000349 for normals (0.000328 to 0.000369). The criterion for a neural advantage failed. Moving the same neural material from two-second to 60-second states increased the errors by 0.086989 and 0.009647. The uncertainty estimates resample 512 training nights conditional on four fixed synthetic surfaces. They leave generalization to other material families open.

## Reproduction and limits

From the research package root run `python -B interaction/contrast.py` with NumPy and assertions enabled. The script reads only the training prefix of each frozen export, uses existing material weights and rebuilds the table from the same training design. A separate scalar implementation checks 12,288 material evaluations across both end coordinates, all nights, both orders, both actions and three step sizes. This checks the programming of the analytic equation.

These endpoints combine engine idle with automatic defrost. We lack a separate heater intervention, intermediate saved state, direct contact, a post-release trace and observed material buffers. The frost value modulates an invented surface on a plane with full support. No spatial clearing pattern, temporal stability, visible improvement or physical accuracy can be inferred. The finest replay remains a numerical reference with unknown residual error.
