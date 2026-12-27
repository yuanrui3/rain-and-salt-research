# Saving a decision alongside a roughness map

An audit needs the original roughness pass or failure at each registered position. Suppose both arrays have already been stored as UNORM16. On the [registered patch](PatchDecision.md), preserving the lookup decisions took **eight extra bytes**. The network needed **21 extra bytes**. Storing one flag at each of the 3,488 positions would take 436 bytes. At eight-bit precision, storing both arrays left every comparison unresolved and saved no flag space.

## What is stored

The decoder already has the stored arrays, their formats, the order of the comparisons and the 1/4096 tolerance. It reconstructs the rounding cells. An exact reference occupies a singleton. When the two cells determine the flag, the decoder emits that answer. Otherwise it takes the next bit from the supplemental message, in increasing frost code and then site order. The encoder reads both original values to supply those bits.

| Method | Bits per prediction | Reference | Flags sent | Extra bytes |
|---|---:|---|---:|---:|
| Network | 8 | Rounded | 3488 | 436 |
| Network | 8 | Exact | 3304 | 413 |
| Network | 16 | Rounded | 164 | 21 |
| Network | 16 | Exact | 70 | 9 |
| Lookup | 8 | Rounded | 3488 | 436 |
| Lookup | 8 | Exact | 3485 | 436 |
| Lookup | 16 | Rounded | 63 | 8 |
| Lookup | 16 | Exact | 22 | 3 |

These are supplemental bytes only, rounded up separately per row. The exact reference costs space of its own. The figures exclude the arrays, framing, integrity checks and decoder. A flipped flag can silently change an answer. The message cannot reconstruct the original roughness or answer a different tolerance query.

## When is this count necessary?

The [design](PatchBitsPlan.md) allows each comparison to have independent real source values consistent with its stored pair. For every deferred comparison we found one strict pass and one strict failure, both inside the actual rounding cells and with any exact reference unchanged. We checked membership using rational arithmetic. Interior witnesses avoid relying on whether a midpoint rounds up or down.

If there are d deferred comparisons, choosing either witness independently gives 2ᵈ different flag arrays with identical stored inputs. Any fixed-length message distinguishing all of them needs at least d bits. The [encoder](patch_bits.py) attains that bound before byte padding. A particular fitted model may rule out many combinations. This lower bound only applies to the independent source choices just described.

Run `python -B intervention/test_patch_bits.py`. The [test](test_patch_bits.py) checks both witnesses, reconstructs the arrays of flags, rejects short or overlong messages and nonzero padding, and flips one occupied bit per message.

An independent integer calculation identifies the deferred positions. NumPy packs their flags with the first flag in the least significant bit. The test replaces every deferred comparison with a witness giving the opposite flag. The stored arrays stay unchanged and every occupied bit flips. A separate pair of examples needs no supplemental message.
