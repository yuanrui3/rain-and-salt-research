# Many player choices inside one skip

Suppose the player can intervene at 64 specified points in a weather sequence. Each intervention adds an independently chosen integer from −255 to 255, clipping immediately to a byte. A single record must answer every possible vector of choices and every starting byte. In this discrete model the exact fixed width is **1,053 bits**. Storing the 65 intervening weather transfers as independent choices takes 1,457 bits even with joint packing.

| Markers | Exact final response, bits | Independent transfers, bits |
|---:|---:|---:|
| 0 | 23 | 23 |
| 1 | 39 | 45 |
| 2 | 55 | 68 |
| 4 | 87 | 113 |
| 8 | 152 | 202 |
| 16 | 280 | 381 |
| 64 | 1,053 | 1,457 |

This result concerns final depth only. A [visit calculation](MarkedVisits.md) prices additional intermediate answers. It excludes marker positions, the common decoder, the cap and the number of choices. It cannot recover the weather sequence or intermediate depths.

## Why the last choice is enough to count the functions

Subtract the minimum of a response over all initial depths and choices. Call the resulting function its shape, with width w equal to its maximum. Let s(k,w) count the shapes for k choices. Initially there is one constant shape. For positive w there are N−w+1 possible starts for a clipped ramp. Every shape admits any floor from zero through N−w.

Assume this floor property holds after k choices. Write the previous response as p+F, where F is a shape. Put one more dose D before an ordinary suffix ramp with start b, width h and floor c. As in the [one-dose calculation](MarkedDose.md), the output becomes

    c + min(h, max(0, F + D − (b−p))).

A zero-width suffix gives just one shape. Otherwise the lowest and highest possible doses expose c and c+h for every earlier query. Holding the earlier inputs fixed and sweeping D, the first rising edge begins at b−p−F. Its maximum over earlier inputs is b−p, since F has minimum zero. Thus the final response determines the entire prior shape and this one shift. It need not determine the earlier floor.

For each prior shape the shift can range from w−N through N−h, inclusive. Choose b or p equal to zero to realize any such shift. The new floor c is free anywhere from zero through N−h, proving the floor property by induction. Consequently

    s(k+1,0) = 1
    s(k+1,h) = Σ_w s(k,w) (2N−w−h+1)    for h > 0.

## Two numbers suffice

Let A count all shapes and let B sum their unused spans N−w. The number of absolute responses is A+B. With T and Q the sums of integers and squares from 1 through N, the initial pair is (1+T,N+Q−T). For h>0 the next shape count is (N−h+1)A+B. Summing gives

    A′ = 1 + T A + N B
    B′ = N + (Q−T) A + (T−N) B.

For N≥2 the matrix of this update has positive entries. Its larger eigenvalue is

    λ = (2T−N + √(N²+4N(Q−T))) / 2.

A positive eigenvector is (N,λ−T). The initial vector is bounded above and below by positive multiples of that vector, as is the constant increment. Iterating these bounds and summing the geometric series shows that A+B grows within constant factors of λᵏ. The bit width divided by k therefore tends to log₂ λ, about 16.096 bits per choice at cap 255. This is a limiting average. The integer width need not rise by the same amount each step. At cap one the response count is 3+2k. At cap zero it is one.

The [independent graph enumeration](test_marked_sequence.py) compared actual tables, normalized shapes, every allowed floor and reflected responses through cap four with two choices and through cap two with three. The [direct index](MarkedSequenceCodec.md) realizes the count.

[Plan](MarkedSequencePlan.md) · [Recurrence](marked_sequence.py) · [All widths](marked-sequence.txt). Columns give cap, marker count, final-response bits and independent-transfer bits.
