# A format that helps each endpoint can lose on the weather contrast

We took the [two bounded slope formats](PatchZero.md) back to the [164 training pairs](PatchStorm.md). At the original coverage, signed slopes reduced the RMS error of individual endpoints on both materials. They also reduced error in the wet-first minus dry-first response when all lights were included. Removing the overhead light reversed the contrast ranking on the analytic material alone.

| Material and lights | Signed endpoint | Unsigned endpoint | Signed contrast | Unsigned contrast | Pairs favoring signed / tied / unsigned on contrast |
|---|---:|---:|---:|---:|---:|
| Neural, all | 0.120728 | 0.301270 | 0.151793 | 0.164247 | 56 / 73 / 35 |
| Analytic, all | 0.121008 | 0.301295 | 0.152369 | 0.163851 | 55 / 73 / 36 |
| Neural, overhead excluded | 0.003655 | 0.003942 | 0.005087 | 0.005170 | 54 / 73 / 37 |
| Analytic, overhead excluded | 0.003675 | 0.003933 | 0.005199 | 0.005153 | 47 / 73 / 44 |

All errors are RMS in linear response units. Each format uses two slope bytes and one roughness byte. Sites, phases, lights and floating targets are held fixed across formats. Counts compare RMS separately within each storm using a 1e−10 tie band. More wins can coexist with larger pooled RMS because counts ignore magnitudes. The ranking pattern persisted when we artificially set both coverage gates to one.

## Why the endpoint advantage can disappear

Let a and b be the reconstruction errors in the two branches under a common light at a common site and phase. The contrast error is a − b. Its mean square equals twice the pooled endpoint mean square minus twice the mean product of a and b. This is an uncentered product. It includes shared bias.

On the analytic material without overhead light, the mean error product at actual coverage was approximately −0.0000000063 with signed slopes and 0.0000021906 with unsigned slopes. The latter had larger endpoint errors but more cancellation. The difference in contrast RMS was small. On the neural material with all lights the signed format had lower contrast RMS but a higher peak contrast error (6.773 versus 6.294).

These are deterministic storage comparisons using the same synthetic training histories. No reserved pair, physical validation or comparison of player preferences is involved.

[Plan](PatchEffectsPlan.md) · [Calculation](patch_effects.py) · [Independent check](test_patch_effects.py) · [Results](patch-effects.txt)

Rows give material, coverage, overhead exclusion flag, format, endpoint RMS and peak, contrast RMS and peak, then the mean branch error product. Counts rows follow the table order within each condition. A [separate accounting](PatchCancellation.md) checks cancellation between histories under the original training penalties. We also tested [how the lighting contrast changes when the simulation schedule moves](PatchDrift.md).
