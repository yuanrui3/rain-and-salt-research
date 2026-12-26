# A local exception budget can fail after a time skip

The [exception count](SparseSites.md) assumes at most k sites deviate from a common transfer. Even when every short window meets this limit, combining windows can exceed it. Two windows with exception sets A and B can differ from the composition of their common maps only inside the union of A and B. Thus the number of exceptions to that composition is at most |A ∪ B|. It can reach 2k when the sets are disjoint. Conversely, clipping can erase differences.

## A reproducible example

Consider 16 sites with cap 255 and a budget of one exception. The first window applies (+3,−2) except at site 2, which first receives +8. The second applies (−7,+2) except at site 7, which also receives +6 between those changes. Starting at 100, the two windows give 96 at ordinary sites, 104 at site 2 and 102 at site 7. Those three distinct answers already prove that one exception is insufficient. A subsequent common +255 resets all transfers to the constant cap.

The [reference codec](sparse_codec.py) decodes the two lists of transfer ranks, composes each pair in order, then searches again for a common map. It stores one tag bit. Under the budget, it ranks the majority map, exception count, ordered subset and replacement digits as in the counting argument. Over budget, it retains every transfer as a digit in base M. The tag makes these two formats distinguishable when concatenated with known shape and budget.

For this example the sparse branch costs 50 bits including the tag. The fallback costs 360 bits, one more than using the unrestricted representation unconditionally. If a fraction p of records fits, the average is 360 − 310p bits before alignment. It beats 359 bits only for p > 1/310. This is an accounting identity. We have no measured frequency for game states. The byte writer stores the tag first, then the rank, least significant bit first. Both endpoints need the site count, alphabet size, exception budget, alignment policy and record count.

If each record starts on a byte boundary, the comparison changes. A sparse record needs seven bytes. A fallback and an unrestricted record both need 45 bytes because the tag fits in the unrestricted record’s padding. With this layout, any sparse record reduces payload relative to separately aligned unrestricted records. The two short windows and their combined fallback take 59 bytes aligned or 58 bytes packed together. This counts three example records for testing. Storing all three is unnecessary for answering the combined query alone.

Run `python contact/test_sparse_codec.py` to enumerate short assignments, check dense ranks and compare composed outputs against every starting value at every site in the example.
