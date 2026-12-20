# When a method gets scored on more frames

The same three predictions can give **opposite rankings for highlight location** depending on which frames enter the average. We constructed a five-frame example to check how to report this ambiguity. It contains no measured images. The primary mean absolute intensity error always uses the whole evaluation window.

## An example with one common frame

Take two fitting frames and three evenly spaced observations between them. Each frame has 50 pixels. The last 45 pixels always have intensity 10. The first five are as follows.

| Frame | First five intensities |
|---|---|
| Left fitting frame | 11, 0, 0, 0, 0 |
| First and second observations | 0, 0, 0, 0, 0 |
| Third observation and right fitting frame | 0, 15, 15, 11, 11 |

The 95th percentile across the 100 fitting values is 10.05. Only strictly higher intensities count as bright. The first two observations have no bright pixels. The nearest frame predicts a bright pixel in both, taking the earlier frame on the tie. The other two predictions and the observations agree on an empty set. In the third observation the nearest frame matches all four bright pixels, interpolation matches two and the mean matches none.

Define disagreement as one minus mean intersection over union (IoU). Lower is better. Exclude an empty union from the mean and report its count.

| Method | Scored frames | Empty unions | Disagreement on scored frames | Disagreement on the common frame |
|---|---:|---:|---:|---:|
| Mean | 1 | 2 | 1 | 1 |
| Nearest | 3 | 0 | 2/3 | 0 |
| Linear | 1 | 2 | 1/2 | 1/2 |

The nearest frame loses to interpolation on the first comparison and wins on the second. Restricting to common frames here removes both false detections. Reporting only the common score would hide that failure.

## What changes in the average?

Any observation with a bright pixel has a nonempty union with every prediction. Therefore a frame scored for only some methods must have an empty observed set. Every method scored on that frame predicts at least one bright pixel, giving IoU zero. The sum of IoUs is the same for each method before and after restricting its scores to common frames. Only the denominator changes.

If a method is scored on n frames and c frames are common to all methods, its mean IoU is c/n times its common mean IoU whenever c is positive. With no common frames, any defined individual mean IoU is zero. A mean over no frames remains unavailable.

## Reproduction and scope

Run `python -B flash/test_highlight.py` from the repository root. The [tests](test_highlight.py) include this example and 72 artificial windows checked with sorted rational values and explicit sets. The [scorer](highlight.py) uses partitioning and Boolean arrays. It interpolates the two order statistics around zero-based index 19(n−1)/20 for n values. It also reports absolute percentile error averaged over every evaluation frame. The threshold uses only fitting samples within each region.

The input associates each scalar with a pixel ID. Each region must keep the same ordered IDs and pixel count across ranks, with exclusions counted by reason. Clipping counts cover the full region and can overlap exclusions. The stationary control uses distinct IDs, the same clock and its own threshold. The caller must establish registration, exposure stability, encoding and timing independently. Passing the arithmetic checks does not establish eligibility for any real sequence.
