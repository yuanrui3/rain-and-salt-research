# A known clear surface changes the compression comparison

**The centred basis improved both midpoint errors in zero of eight phases.** In every phase it reduced roughness error but increased angular error relative to three stored frost maps with an implicit clear state. The [rule published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/19f1ff66272e9ffa8a834202c2e11547f9d9200f/texture/Plan.md) required seven joint wins and no increase in either worst case. We retain the anchored direct method as the reference.

## What fits in the same space?

On this synthetic surface the clear material is identical at every texel. We can store three maps at one-third, two-thirds and full frost and supply clear glass as a constant. That gives four interpolation keys for the cost of three. The [raw pilot](Pilot.md) charged one of the three maps for clear glass. It also used a different quantizer, phase and channel layout. Comparing these experiments alone cannot isolate the reason the ranking changed.

The following are **medians across eight phases**. Each entry first takes the 95th percentile over one phase. Midpoint errors pool fifteen unseen frost levels. Change errors compare the predicted and reference differences between successive keys on the sixteen-level grid. The normal change uses Euclidean vector length in place of degrees.

| Method | Padded bytes | Midpoint angle (°) | Midpoint roughness | Normal change | Roughness change |
|---|---:|---:|---:|---:|---:|
| Sixteen maps | 393600 | 0.17585 | 0.003930 | 0.004465 | 0.004900 |
| Three maps including clear | 73896 | 0.33022 | 0.012534 | 0.002203 | 0.005087 |
| Three maps plus known clear | 73896 | 0.20668 | 0.006150 | 0.001684 | 0.003546 |
| Mean and two directions | 73896 | 0.21770 | 0.005263 | 0.001737 | 0.002397 |
| Clear and three directions | 73896 | 0.20595 | 0.004760 | 0.000688 | 0.000816 |

Worst phase midpoint angle rose from 0.21020° with the anchored direct method to 0.22206° with the centred basis. Worst phase roughness error fell from 0.006184 to 0.005322. At zero frost the centred basis still left a median phase p95 angular error of 0.30651°. Both anchored methods reproduced the clear surface exactly. No XY value left the unit disk and no roughness needed clamping in any of the 40 cases.

## Why check changes as well as snapshots?

The full sixteen-map control had lower midpoint errors than the anchored basis in every phase. Yet the anchored basis estimated changes between neighbouring keys more accurately in both channels in every phase. Shared errors can cancel on subtraction. For example, adding the same offset to every roughness value would distort every snapshot but preserve every difference. These measurements do not establish what caused the cancellation or how smooth the result would look in motion.

The anchored basis beat the anchored direct method on midpoint angle in only three phases. At full frost it had larger errors in both channels in every phase. These secondary results do not alter the primary decision.

## Reproduction and limits

[All 40 rows](results.txt) include unpadded bytes, separate clear and full frost errors, and repair counts over all 31 levels. The names anchored, centred and offset refer to three maps plus known clear, mean plus two directions and clear plus three directions, respectively. All values are from decoded bytes. This is a CPU study of eight variations of one synthetic equation. It does not measure hardware filtering, viewing conditions, download size, frame rate or real material agreement.

From the repository root run `python texture/test_blocks.py`, `python texture/test_storage.py`, `python texture/measure.py` and `python texture/audit.py`. The [toy checks](test_storage.py) recover basis directions from a small Gram matrix and inspect binary16 coefficients. The [second reader](audit.py) shares the reference and [packer](storage.py) with the [primary calculation](measure.py). It unpacks selectors bit by bit, reconstructs keys before interpolation and computes angles from cross and dot products. It checks all 40 rows within 10⁻¹⁰ absolute tolerance.
