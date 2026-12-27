# Reuse coverage without changing a single prediction

The [7,616-byte prediction stream](OwnCoverageCost.md) spends 984 bytes on six additional coverage bytes per storm pair. Of those 984 values, 913 exactly matched the first schedule of the first arm for the corresponding order. Only 31 of 164 pairs needed corrections. Storing each actual difference and a mask recovered **750 bytes** while preserving every predicted coverage byte and all decoded material bits.

| Layout | Parameters and features | Two predicted anchors and eight frost codes per pair, total | Masks | Offsets | Exceptions | Total |
|---|---:|---:|---:|---:|---:|---:|
| Original with six additional bytes per pair | 4,172 | 2,460 | 0 | 0 | 984 | 7,616 |
| Byte mask | 4,172 | 2,460 | 164 | 40 | 71 | 6,907 |
| Six-bit mask | 4,172 | 2,460 | 123 | 40 | 71 | 6,866 |

The smallest layout is 234 bytes larger than the privileged reference layout. Equality of coverage bytes says nothing about equality of frost, underlying thickness, or material outputs across schedules. Every frost code is retained. [Reusing equal frost codes](FrostReuse.md) brought the total to 6,266 bytes. [Standard codecs](ReplayControl.md) performed well for whole-stream storage. The only loss here was already present before this extra storage step.

The decoder checks the stream sequentially before trusting the offset table. A direct read uses at most seven preceding masks to find the exceptions for that pair. We verified all reverse-order reads and compared the reconstructed fields byte for byte. These results describe a fixed synthetic training set. They give no bound on exception rates elsewhere, access time or game size.

See the [plan](CoverageReusePlan.md), [codec](coverage_reuse.py), [invented cases](test_coverage_reuse.py) and [output](coverage-reuse.txt).
