# A local rime index without a forecast table

The previous [forecast counts](PatchBits.md) assumed free prediction tables. Here the decoder needs the signed heat, current frost byte and an auxiliary integer. In our 26 cold continuations **five auxiliary bits** kept subsequent frost-code error within one level for every admitted grid value and every original start. An unconditional grid needed seven bits for this future-error criterion and still changed the initial packing somewhere in 15 grid families at that width.

A [weather-dependent bound](PatchEnvelope.md) tests when the guarantee extends beyond the samples.

## Encoding

For frozen states find the first and last 16-bit grid points reproducing the initial frost byte by binary search. The grid represents rime as j/65,535. Round to the nearest admitted point, breaking ties upward. For M points and b bits, send floor(2ᵇ i/M) for relative index i starting at zero. The decoder computes the first and last index in the bin and restores the lower integer midpoint. Empty bins are invalid. For liquid only zero is admitted. The control uses the full grid on ice.

The conditioned decoder preserved initial packing at all widths. It reproduced every sampled future frost byte for all admitted grid candidates at 15 bits and all original starts at 14. At nine bits seven original branches had some future error. At ten bits nine did. A finer bin can move its representative across a threshold. The unconditional method was exact for both groups at 16 bits.

These costs exclude the existing packing and heat. With binary64 heat and an eight-bit frost field the five-bit index brings those fields to 77 bits before alignment. Keeping all three packed bytes instead gives 93 bits. No storage for future weather or lookup tables enters the index. The measured error concerns packed frost before shading, at the declared times and weather only.

[Plan](PatchLocalPlan.md) · [Calculation](patch_local.py) · [Independent scalar and grid checks](test_patch_local.py) · [Results](patch-local.txt)

Scheme 0 is conditioned and 1 is unconditional. Summary rows give width and two triples for grid and original starts. Each triple counts branches with initial packing errors, branches with future errors and the maximum future error. Family rows give branch index, exact grid-only trajectory width and the first widths meeting zero and one future level for the grid, then for the original.
