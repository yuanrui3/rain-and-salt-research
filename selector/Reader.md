# Checking the block choices

The [design](Plan.md) fixes the alternatives and what counts as a win. Each 4 × 4 square gets a single bit. All four endpoints of the weather and defrost comparison use that bit, as do all other frost values in that square. The decoder has no weather inputs beyond the frost level being queried.

## Stream layout

Byte offsets below start at zero. Each end is exclusive. The [original encodings](../texture/storage.py) are temporary encoder inputs.

| Bytes | Contents |
|---|---|
| 0–144 | Three direct map ranges then three basis ranges, each with three minima and three maxima as little-endian floats of 32 bits |
| 144–240 | Sixteen rows of three basis weights as little-endian floats of 16 bits |
| 240–368 | 1,024 bits, one for basis and zero for direct, least significant bit first |
| 368–74,096 | 1,024 groups of three records, each containing 8 bytes apiece for X, Y and roughness |

The [packer and reader](stream.py) bring the original XY and roughness planes together in each record. The reader recovers a map's ranges from the block's method. It interpolates direct keys or basis coefficients before reconstructing the third normal component. For the weather comparison it interpolates unprojected key outputs, which is equivalent by linearity. The two pure controls use 73,800 and 73,896 meaningful bytes. Zero padding brings each to the mixed capacity. This pays for both sets of scales and a full selector in each mixed stream. No selector statistics or original streams are required at decode time.

## Separate checks

1. The [byte audit](verify.py) walks every record and reconstructs the expected positions directly from the source layouts. A [second reader](../texture/audit.py) unpacks the pure streams as bit planes. Selecting their decoded texels must reproduce all 16 keys and 15 midpoints of the mixed reader. The checks include an all-direct stream, an all-basis stream, complementary checkerboards and nine isolated bits on both sides of byte and row boundaries.
2. A separate loop recomputes each choice from the reference normals and independently decoded keys. A mask error is a failure even if the sampled sites are unaffected. The inputs to selection contain no nights or action labels.
3. The [replay](study.py) computes the two pure errors at each site, then gathers their contributions with the frozen bit. It independently scores the decoded mixed field. These calculations must agree because every branch uses the same bit. This identity would generally fail if the bit changed with the endpoint or if interpolation mixed neighbouring blocks.
4. The [table reader](audit_report.py) checks coverage, feasible counts of differing bits, the pure controls, the endpoint and cross terms, and all phase and pooled decisions. It averages offsets within phase before counting phases for the moving-site sensitivity analysis.

Run the invented tests before scoring. The final two commands regenerate the report and check the saved table.

```sh
python -B selector/test_stream.py
python -B selector/test_study.py
python -B selector/test_report.py
python -B selector/study.py
python -B selector/audit_report.py
```

Use one numerical thread for comparison with the archived tables. The earlier study's pure controls use the same phases and nights. Reproducing them checks implementation, without adding independent observations.
