# The cost of giving a tile its own frame

A single 5° tilt pushed **4,899–4,927 of 5,248 pairs** beyond the ±0.075 range in the [paired storage comparison](PairStorage.md). Even ±0.125 lost 58–85 pairs. Encoding in a local frame fixed those overflows with a small header. Changing that header also introduced jumps in reconstructed normals.

## Test the rotation first

We rotated all normals together around the y axis. Both narrow ranges failed every nonzero rotation because any overflow rejected a field. At ±1 all independent controls and the paired slope method passed all five angles. The paired horizontal midpoint passed every field at 0° and 5°, one of four at 15°, and none at 30° or 40°. At 40° its peak endpoint angle errors exceeded 0.011°, above the 0.01° limit, even though every relative drift error stayed below 10%. Undoing the known rotation before coding restored every untilted code and metric within the specified checks. See the [plan](PairRotationPlan.md), [rotation sweep](pair_rotation.py) and [counts](pair-rotation.txt).

## Encode a frame using the two endpoints together

Each tile holds 16 pairs on one schedule. Compute the direction of the sum of its 32 normals. Store two quantized slopes for that direction. Use the shortest rotation from vertical to the decoded direction to define the frame on both sides. Neither the encoder nor decoder uses the test angle. The decoder needs the fixed format and the bitstream.

| Smallest passing format per method | Coordinate range | Frame bits per tile | Bits per pair before header | Bytes per field | Worst angle | Worst relative drift error |
|---|---:|---:|---:|---:|---:|---:|
| Paired slopes | ±.125 | 12 | 46 | 30,668 | .009952° | 5.52% |
| Paired horizontal | ±.125 | 12 | 46 | 30,668 | .009957° | 5.52% |
| Independent slopes | ±.075 | 16 | 56 | 37,392 | .000370° | 9.42% |
| Independent horizontal | ±.075 | 16 | 56 | 37,392 | .000371° | 9.44% |

All four formats passed all 20 combinations of rotation and field. The 328 headers cost 492 or 656 bytes when concatenated without alignment. Independent codes gave considerably smaller endpoint errors. The two paired methods used 18% fewer bytes than the independent methods under the same acceptance criteria. The paired slope code at ±1 also passed without headers at 34,112 bytes.

At ±.075 with six bits per slope, the 5° case still overflowed four tiles per field for paired records and six for independent records. Every other tested width and range combination passed. The first implementation stopped on an array dimension error before completing a field. The corrected test reduces all coordinate axes within each tile. See the [design](TileFramePlan.md), [sweep](tile_frame.py), [results](tile-frame-checked.txt), [quaternion byte replay](tile_pack.py) and [decoded metrics](tile-pack.txt).

## A frame can change discontinuously

We deliberately placed each tile just to either side of the first positive boundary for the horizontal header code. The rotations differed by only 2 × 10⁻⁸ radians. After undoing each rotation the reference normals were identical. In both paired methods **every tile** had at least one endpoint jump above 10⁻⁶ in Euclidean length. Only 135–140 tiles per field exceeded that threshold for the ordered difference itself. Holding the lower header fixed reduced these counts to zero or one for endpoints and zero for differences. Local rounding can still change even under a fixed header. On a [moving path](FrameHold.md), keeping headers longer increased RMS jumps of the stored difference. Parallel transport reversed that effect for the slope method.

The independent methods had 172–185 tiles with endpoint jumps and 173–183 with difference jumps, falling to 7–20 for each measure with fixed headers. The y slope code never changed. The formats have different boundaries and precision. This [constructed test](FrameSwitchPlan.md) measures sensitivity at a boundary, not how often it occurs or whether it causes visible flicker. See [code](frame_switch.py) and [all jumps](frame-switch.txt). None of these tests measures storage for a standalone playable world.
