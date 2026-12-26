# Five cells save one byte under a shared thickness constraint

Take one coverage byte and either eight or sixteen bits of frost. The two codes must come from the **same** nonnegative thickness and a rime fraction in [0,1]. Under the real-arithmetic [joint interface](JointBytes.md), five is the smallest number of independently selectable cells that saves a whole byte in a fixed-length block. This is a storage result for a known format and count. It makes no assumption about correlations among neighboring cells.

| Frost precision | Valid pairs per cell | One cell | Two | Three | Four | Five | Unpacked five |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 bits | 20,289 | 2 | 4 | 6 | 8 | 9 | 10 |
| 16 bits | 5,149,415 | 3 | 6 | 9 | 12 | 14 | 15 |

Sizes are in bytes, excluding shared tables and metadata.

## Why five?

For frost precision b, replace 867/4 in the [earlier formula](JointBytes.md) by 17(2ᵇ−1)/20. The coverage intervals stay fixed. The original exact rational brackets still agree at both endpoints for every maximum frost code, including at sixteen bits. Every smaller code can be attained by reducing rime. Summing the resulting row lengths gives the two counts above.

Let R be the count. A block of n independent cells has Rⁿ possibilities. The smallest number of whole bytes is the least m with 256ᵐ ≥ Rⁿ. For n from one to four, removing one byte would leave fewer codes than possibilities. At five cells the minimum widths are 72 and 112 bits respectively. These fit exactly into nine and fourteen bytes. Some bit patterns remain unused.

## Stream layout and costs

The [codec](joint_blocks.py) ranks each pair by coverage first and frost second. Starting at zero, multiply by R and add each rank, then write the resulting integer most significant byte first. Repeated division by R recovers the ranks in reverse order. The decoder rejects wrong lengths and reserved integers. It cannot detect arbitrary corruption of a valid code into another valid code.

With a known stream length N, full five-cell blocks followed by a shorter final block save floor(N/5) bytes. For example, 656 independent records cost 1,181 or 1,837 bytes instead of 1,312 or 1,968. These are hypothetical layout sizes. Four cells per storm kept separately would save nothing. A lookup table of 257 offsets stored at two or three bytes each costs 514 or 771 bytes before alignment, more than the 131 bytes saved in this example. A read may have to decode five cells. No hardware speedup follows.

The count excludes records mixing predicted frost with reference coverage, separately rounded final support and out-of-range inputs. Check admissibility before encoding. Floating-point implementations can disagree with ideal arithmetic near a boundary. An application needing exceptions must budget for them separately.

Run `python normal-geometry/test_joint_blocks.py`. The independent count brackets each frost threshold on a grid of spacing 2⁻⁴⁸ mm and checks both neighbors yield the same coverage. It agrees on all 256 row lengths at each precision. The test checks every row endpoint and the first excluded code, compares integer packing with byte-wise carry propagation, and verifies reserved blocks and round trips on deterministic samples.
