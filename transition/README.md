# Learning a pond update from the game's physics

**Keep the new test sets closed.** Learning a correction to a coarse physical update improved rime but increased errors in heat and in the effect of swapping two weather events. A direct solution of the underlying equations was more accurate across all three quantities. This is a development result for a simple model of one pond cell. The experiment uses the game's numerical state as its target. It cannot establish agreement with a real pond.

[Design](Plan.md) · [Discrete and continuous control](cell.py) · [Training and rollout](rollout.py) · [Results](results.txt)

## What changed from the first pilot

The [frost predictor](../dynamics/README.md) learned to read a fixed set of memories. Here a fitted model modifies the next state, and all future steps use its own predicted heat and rime. A failure accumulates through the sequence. This experiment has no defroster, moving camera or new rendering.

We simulated 512 training and 128 development pairs. Each pair swaps two weather events. Half the pairs put precipitation in the cold event and half in the warmer one. The same final block follows both orders. In 11 pairs a wet-first history gave over 0.2 mm more ice. In four pairs the opposite was true. In 103 pairs the absolute difference was at most 0.02 mm. The strong contrasts are too few to support a claim of robust order sensitivity.

## Error after the common block

The target is a ten-second replay of the native equation. Heat is signed and scaled in mm of ice equivalent. Rime ranges from 0 to 1. The final column measures mean absolute error in wet-first minus dry-first thickness.

| Method | Heat | Rime | Order effect, mm |
|---|---:|---:|---:|
| Native step, up to an hour per block segment | .036415 | .022997 | .011167 |
| Learned correction over that step | .051054 | .013437 | .017701 |
| Native 60-second replay | .000627 | .000344 | .000173 |
| Continuous solution | .000126 | .000068 | .000035 |

All three learned-versus-coarse paired intervals exclude zero on this development sample, with opposite directions across metrics. The [log](results.txt) includes values. The warm 184-minute washout cleared all 256 branches in all methods. With eight pieces per block the largest change in learned heat was 1.960 mm equivalent. The continuous solution changed by less than 4 × 10⁻¹⁵. The learned correction has a guard at zero duration but no constraint making it vanish smoothly on short steps. New short steps also extend beyond the training range. Both are plausible causes of drift.

## Why a simple control matters here

For one cell with fixed meteorology, fetch and offshore depth, use the coefficients of [the pond cell](cell.py). Let a be net forcing scaled to ice-equivalent mm per hour, b the positive rate of sensible heat loss, H the signed heat, D the deposition target and k the hourly rime relaxation rate. The continuous limit is

    dH/dt = a − b max(H, 0)
    dR/dt = k(D − R) while H < 0, with R = 0 in liquid

In liquid the solution approaches a/b exponentially. In ice H changes linearly. For constant forcing at most one transition occurs. Solve its time explicitly, reset rime at melt, and use the remaining duration in the second phase. The reference implementation in the game uses discrete steps. Across endpoints the mean absolute heat discrepancy between the continuous control and numerical replay fell from .000338 to .0000677 as the step fell from ten seconds to two. This supports the limiting calculation. No runtime comparison was conducted. The game's full hourly cache also uses a fixed clock independent of observations. Repartitioning the coarse step in this isolated experiment is different from querying that cache.

## Reproduce

Run `python3 transition/rollout.py` from the repository root. The public [NumPy implementation](cell.py) supplies the same discrete and continuous toy physics without engine libraries. The original experiment used a compiled simulator. The reference report retains its values for comparison. The script handles training and development only.
