# Seven bits for the difference now, ten after five more steps

An action and its omission leave a site at two depths. We want to save how a shared sequence of weather updates changes their signed difference. We know how long the recorded sequence was. We also know how many more shared updates the reader may ask about.

For a [16-tick record](Budget.md) at cap 255, 525 depth maps are possible. If we only need the current signed difference for any starting pair, 108 classes suffice. If the reader can append up to four steps, 511 classes suffice. **A fifth future step separates all 525 maps.** The archive then needs ten bits, the same as saving the full update.

The distinction is between the length of the **recorded past** and the range of **future questions**. Both past and future use the same invented rule. Each step adds −1, 0 or +1 and clips to the integers from 0 through N. The decoder knows the cap, past budget B and future budget h. It receives the starting pair and a common continuation of length at most h at query time. No conversion to physical time or pressure is implied.

## Why a fifth step matters

Consider two possible 16-tick records. Both begin with nine upward steps. Record A then takes five downward steps and waits twice. Record B takes four downward steps and waits three times. For any starting depth x the two results are min(x, 246) + 4 and min(x, 246) + 5. Both lie at least four units from either boundary. Any shared continuation of at most four ticks preserves the same difference between starting depths under both records.

Take starting depths 246 and 0. Each row below starts from the same two depths and applies one record to both. A fifth downward step clips the shallower depth in A.

| Record | After the record | After four downward steps | After five downward steps | Final difference |
|---|---|---|---|---:|
| A | 250, 4 | 246, 0 | 245, 0 | 245 |
| B | 251, 5 | 247, 1 | 246, 0 | 246 |

This pair shows why some offsets matter again. The count below establishes the change in bit width across all records.

## Which offsets can the reader distinguish?

Write a nonconstant past map as

    f(x) = l + min(w, max(0, x − s)),     r = N − w.

At fixed r and s the [shortest path calculation](Budget.md) allows exactly the offsets 0 ≤ l ≤ r with |s − l| ≥ 2r − B. The present difference eliminates l. It still determines the rising interval when every starting pair can be queried. Testing adjacent depths finds exactly the edges where the map rises. All constant maps have zero difference forever. They contribute one class if B ≥ N and none otherwise.

The output interval has l units of room below and r − l above. Offsets in [h, r − h] all agree because no allowed continuation can push either end beyond a boundary. This holds even if the affordable offsets in that interval are disconnected.

For two allowed offsets a < b, take the starting pair (s+w, s). If a < h, moving down a+1 times shrinks the first difference by one and leaves the second unchanged. If r − b < h, moving up r − b + 1 times shrinks only the second. These cases cover every pair outside the shared interior class. For raw depth, motion in one direction therefore suffices to witness each distinction. A [nonlinear shading table](Horizon.md) can require a change of direction.

The [counter](budget_contrast.py) starts from the number of affordable nonconstant maps plus the possible constant class. For each (r,s), if q affordable offsets lie in [h, r − h], subtract max(0, q − 1). As an independent terminal count, minimizing the path cost over l gives r + min(s, r − s), attained at an endpoint. Thus at h = 0 each r from 0 through min(B,N − 1) contributes min(r + 1, 2(B − r + 1)) classes.

## When does the last ambiguity disappear?

Two distinct interior offsets require r ≥ 2h + 1 and hence N ≥ 2h + 2. At least one of them has distance from s at most r − h − 1, since only one can attain the extreme distance r − h from a fixed s. Its cost is at least r + h + 1 ≥ 3h + 2.

Conversely, if N ≥ 2h + 2 and B ≥ 3h + 2, choose r = 2h + 1 and s = 0. Offsets h and h+1 satisfy the budget and remain indistinguishable through h steps. A further downward step after h downward steps separates them. Therefore the first horizon that attains the unrestricted continuation count is exactly

    min(floor(N/2), floor((B + 1)/3)).

The count can increase without increasing the fixed-width bit requirement. Even at the final horizon, constant maps share a single class, so the count can be smaller than the number of [absolute depth maps](Budget.md).

## Counts for cap 255

Each row gives class counts at horizon zero, one, just before saturation and at saturation. A dash means the terminal query already distinguishes every class that any continuation could separate.

| Past ticks | Now | One more | First full horizon | One before full | Full |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 | — | 1 |
| 1 | 3 | 3 | 0 | — | 3 |
| 8 | 33 | 73 | 3 | 93 | 95 |
| 9 | 40 | 89 | 3 | 119 | 125 |
| 10 | 48 | 108 | 3 | 147 | 161 |
| 16 | 108 | 254 | 5 | 511 | 525 |
| 17 | 120 | 284 | 6 | 613 | 615 |
| 33 | 408 | 993 | 11 | 3,717 | 3,723 |
| 50 | 901 | 2,215 | 17 | 12,049 | 12,051 |
| 255 | 22,015 | 54,864 | 85 | 1,422,777 | 1,422,783 |
| 510 | 32,641 | 97,917 | 127 | 5,558,917 | 5,559,681 |
| 4,000 | 32,641 | 97,917 | 127 | 5,558,917 | 5,559,681 |

The [codec](contrast_codec.py) lists one affordable representative per class. Apply that representative to both starting depths, apply the requested continuation to each, then subtract. Distinct classes disagree on some legal query, so the minimum fixed-width size is the ceiling of the base-two logarithm of the count. Saving a representative does not promise the correct absolute depth or support a continuation beyond h.

Run `python -B contact/test_budget_contrast.py` and `python -B contact/test_contrast_codec.py`. The first constructs past and future tables without the formula and compares all ordered starting pairs through cap eight. The second checks representatives on small caps and checks the block counts and selected labels at cap 255. It also constructs every 16-tick map at cap 255 and tests every reachable continuation through six more steps. The counts from horizons zero through six are 108, 254, 373, 461, 511, 525 and 525. These tests concern exact integer responses. They do not measure rendered visibility, engine storage overhead or material recovery.
