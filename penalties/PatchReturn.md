# A cold night separated all 13 matched patches

Two synthetic storm histories can produce the same roughness readings and still respond differently to identical weather. We kept the 13 [previously identified pairs](PatchCollision.md) with different frost codes but equal current and adjacent-code readings in both materials. We then let the underlying heat and rime evolve. At each minute we sampled only the **current** roughness byte at each of the 16 centres.

| Shared continuation | Ever separated | First separation in minutes, min / median / max | Separated at minute 184 | Matched again after a separation | Largest byte gap |
|---|---:|---:|---:|---:|---:|
| Original thaw | 0 / 13 | — | 0 | 0 | 0 |
| Constructed cold night | 13 / 13 | 2 / 12 / 19 | 12 | 3 | 30 |

The table applies separately to the neural and analytic materials. Even the three pairs with no initial coverage on either branch later separated in the cold. The other ten comprised seven with one zero gate and three with both gates positive. Three pairs matched again at least once after separating. A later match alone cannot establish that the history has ceased to matter.

## What a predictor would miss

For a fixed pair, a deterministic predictor given only the initially equal 48 bytes and identical subsequent forcing must give both branches the same answer. At the largest observed separation of 30 levels, any such common answer incurs an error of at least 15 levels on one branch at that site and minute. This follows from the triangle inequality. A predictor retaining heat, rime or other history is outside that argument. It gives no lower bound on average error or on the number of bits needed. [Restart experiments](PatchMemory.md) distinguish identifying a branch from correctly advancing it.

## Controls and limitations

We kept the original ten-second reference endpoints and applied each continuation to both branches of every pair. The cold event uses −6 °C air, 2 °C water and no precipitation for 184 minutes. It was chosen to probe reappearance. Only the thaw comes from the original synthetic storm sequence. The selection and weather choices preclude estimating a natural frequency.

The primary calculation evaluates a continuous constant-event solution at integer minutes. Starting both branches from the first state produced no differences. A separate ten-second update agreed on whether each pair ever separated and on the first sampled minute. An [independent scalar check](test_patch_return.py) reconstructs the continuous solution one minute at a time, including cooling from liquid through freezing, and checks both solvers' packed observations at every sampled time. The first version of that check assumed all starting states were frozen. It stopped on liquid input. We added the liquid case and retained the original experimental output.

A match here concerns quantized roughness at selected sites. It does not test image visibility, player perception, production rendering or ice safety. Minute sampling can miss shorter changes.

[Plan](PatchReturnPlan.md) · [Calculation](patch_return.py) · [Results](patch-return.txt). Each material row gives the table statistics followed by counts by initial number of zero gates, from zero to two. The ten-second rows give ever-separated count, disagreements in ever status and disagreements in first minute including nonappearance. The final row gives the intersection across materials.
