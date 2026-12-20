# A possible independent melt sequence

[Recorded index audit](index.txt) · [Directory parser](catalog.py) · [Second parser](verify.py) · [Header reader](camera.py) · [Offline controls](results.txt)

Chen Liu and Tobias Ritschel describe ice melting on a black acrylic surface in their [capture notes](https://github.com/ryushinn/ode-appearance/blob/main/data/README.md). The [prepared release](https://doi.org/10.5522/04/27284520.v1) and [raw release](https://doi.org/10.5522/04/27284667.v1) are credited to the authors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Here we summarize public directory metadata. No source images or individual image records are distributed.

## What the directory establishes

On 18 December 2026 two reads of the prepared ZIP directory yielded the same digest. Two parsers agreed on the names, sizes, offsets, compression and CRC fields of 4,243 entries. We read 535,556 bytes of directory and footer data per check. The archive declares 100 distinct ice JPEG entries in one contiguous span of 616,231,835 bytes, about 4.8% of the 12,839,626,224-byte file. This makes selective access plausible. The full-file checksums in the report come from the publisher's catalog. We did not recompute them.

The numerical suffix gaps were 10, 12 or 13. These values cannot calibrate elapsed time. No image content, camera clock, measured illumination or registration has been verified. Archive order does not establish acquisition order.

## What would allow a timing comparison?

Require consistent ordering evidence, strictly increasing capture times and consistent time offsets to use elapsed time. Suspend that comparison on repeated byte digests, reversed or repeated clocks, or offset conflicts. Missing clocks require independent order evidence before a separate rank-only analysis. Review changes in exposure, flash flags, orientation, colour encoding and other settings against stationary scene regions before attributing changes to the ice. Header agreement alone cannot certify stable lighting.

A future diagnostic would reserve a contiguous interior interval and adjacent buffers before inspecting pixels. Compare interpolation against a constant per-pixel mean and a nearest available frame. Camera motion, unstable reference areas or clipping can invalidate a comparison. A single evolving view cannot identify the underlying geometry, reflectance, local weather response or effect of a player action.

## A control for elapsed time

We tested the [scoring code](interpolation.py) on invented sequences only. It takes registered intensity samples with a fixed common set of pixels. The caller supplies a contiguous evaluation window, equal buffers on either side and a strictly increasing clock. Each prediction uses only the fitting intensities outside the window and buffers. The three predictions are the mean of the fitting frames, the nearest fitting frame in time (earlier on a tie), and linear interpolation between the flanking fitting frames.

For each method, average absolute errors over pixels and then over frames. Subtract the smaller of the two control averages from the interpolation average. A negative difference means interpolation beat both controls. Choosing the better control separately for each frame would use the evaluation answers. In a constructed example, both controls have mean absolute error 0.5 but choosing between them frame by frame gives zero.

Run `python -B flash/test_interpolation.py`. Ten [offline tests](test_interpolation.py) include an independent rational calculation on 657 synthetic windows with irregular clocks. They also check time ties, the exclusion of buffered samples, unchanged signals, and sequences where either control beats interpolation. The example windows are synthetic. The scorer cannot certify that pixels correspond, clocks reflect capture order or intensities are linear. It provides no evidence yet about the ice images.

A [five-frame example](Highlights.md) shows why the secondary highlight comparison reports both empty unions and scores on common frames. Changing the denominator alone can reverse the ranking of the nearest frame and linear interpolation.

## Reproduction

Run `python -B flash/offline.py` from the repository root. Three ZIP directory tests and six camera tests use constructed inputs and mocked range requests. They cover large offsets, inconsistent records, missing clocks, duplicate content identifiers and clock conflicts. They do not inspect real camera tags.

Optional network verification from this directory with Python 3.12 and curl 8.7.1 or compatible uses `python -B verify.py | cmp - index.txt`. It checks the two public catalog entries and four exact ranges of directory metadata only. If the pinned responses or file identities change, stop and review the version. The default reproduction suite never invokes this network step.
