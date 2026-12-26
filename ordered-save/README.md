# Storing the same replay decisions in fewer bits

A liquid cell stores a code. The shared table tells the simulator which code to choose for an initial heat and which heat to restore from that code. The [storage comparison](Plan.md) changes the table's layout. Every recovered integer has to agree with its original value.

## Why alternating the columns works

In this invented four-bit example, the heat domain runs from 0 through 15.

| Record | Last input assigned to record | Heat to restore |
| --- | --- | --- |
| 0 | 4 | 1 |
| 1 | 9 | 4 |
| 2 | 15 | 12 |

The last input is implicit for the final record. Two individual streams would hold (4, 9) and (1, 4, 12). Alternating them in record order gives (1, 4, 4, 9, 12). Both occurrences of 4 matter. Here a code can restore a heat on the edge of the previous interval. Sorting arbitrary words would lose their roles. The [construction](../grid-cover/construct.py) already puts these particular words in order.

For this example, split each word into one low bit and the remaining high bits. The integer quotients are (0, 2, 2, 4, 6). Add each zero-based position to its quotient to get five distinct marker positions (0, 3, 4, 7, 10). The decoder counts markers, reverses that addition and reattaches the low bits. This is a fixed-schema application of [Elias–Fano coding](https://vigna.di.unimi.it/ftp/papers/QuasiSuccinctIndices.pdf).

Small examples need not save whole bytes. The five original four-bit values take 20 bits. The low bits and markers take 17 bits. Both occupy three bytes after padding. On a larger table the difference can survive padding.

## What the measurement covers

The payload is shared across cells. It does not multiply by the number of saved cells. Each liquid cell still stores two bytes. A reader that expands the table on load gives up the payload saving in resident memory. The experiment measures neither query latency nor random access without expansion.

## Measured costs

On the [fixed restart table](Results.md), packing the columns separately saved 99,336 bytes. Interleaving saved another 7,681 bytes. The width of the uncompressed integers remained 32 bits. A second reader recovered each value from its position in the bit stream, and both layouts reproduced the original 245,780 bytes exactly.

The reduction applies only to the shared table. We did not measure a whole game or compare filesystem compressors.
