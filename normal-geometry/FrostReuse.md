# Exact reuse across schedules and model arms

Keeping two frost anchors per storm pair took **6,266 bytes** for the entire predicted replay. Four anchors took 6,498 bytes even though they produced fewer exceptions. The 260 bytes saved on exceptions and 41 on masks did not offset the extra 533 bytes of anchors.

| Anchors per pair | Frost anchor bytes | Mask bytes | Index bytes | Exceptions | Exception bytes | Total including shared data | Saved vs 6,866 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two | 533 | 123 | 40 | 514 | 836 | 6,266 | 600 |
| Four | 1,066 | 82 | 40 | 354 | 576 | 6,498 | 368 |

Each layout includes 4,172 bytes of network parameters and site features plus [562 bytes of coverage data](CoverageReuse.md). The first schedule of the first arm supplies two 13-bit frost codes per pair, one per order. With four anchors each arm supplies its own first schedule. We preserve every unequal code in full. The 164 pairs come from the same previously inspected synthetic training set.

We store coverage exceptions forward from the end of the fixed arrays and frost exceptions from the end of the payload in reverse byte order. This keeps the two variable streams independently addressable given the total length. Each has a cumulative count every eight pairs. Direct lookup after validation inspects at most 16 masks including the two for the requested pair. Sequential decoding and all reverse-order reads reproduced the original 7,616 bytes. The source replay already rounds frost and stores binary32 parameters. No additional rounding occurs here.

Layouts that exchange more index bytes for fewer lookups could perform differently. A [block layout](ReplayLocality.md) reduces the average single-request line count at equal size. The experiment measures neither speed nor compression of an entire game. See the [protocol](FrostReusePlan.md), [implementation](frost_reuse.py), [boundary checks](test_frost_reuse.py) and [counts](frost-reuse.txt).
