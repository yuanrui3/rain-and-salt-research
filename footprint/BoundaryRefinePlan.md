# Can a replay stop sending precision once the means are certified?

The [closed interval analysis](BoundaryBounds.md) already showed where uniform scalar precision can certify a reversal. On the same synthetic histories and 201 phases, keep the original 332 eight-bit codes at the 110 earlier and 56 later shared sites. Assume the decoder already knows the shared site IDs at both times. Test whether it can certify both strict mean directions by receiving only additional interval halves. It may not use unrounded reference outputs for its decisions. The encoder knows the unrounded values. The test concerns an audit record, without claims about texture size or performance.

Compare three deterministic schedules.

1. Refine every endpoint on each pass. No equality side information.
2. Send a fixed 166-bit map marking sites with identical film across orders at each time. Refine both endpoints only at sites with unequal film. The decoder may treat marked equal films as exact zero contrast.
3. Send the same map. Refine as in 2 until the observed increase is certified. From then on refine only unequal retained sites at both times. If the retained decrease is certified first, continue as in 2 until both signs hold.

Start with the closed nearest-code intervals for codes in [0,255], clipped to [0,1]. Each pass adds one bit per selected endpoint, choosing the half containing the true value. Choose the upper half at equality and keep the interval closed. Use the same independent interval inequalities as the earlier study. Test stopping before any pass and after each of up to eight passes. Pass order, endpoint traversal, cap and decoder decision are fixed. Do not charge a length, index or padding field for this self-terminating bitstream. Charge the entire map separately for every phase, even though the fixture repeats. Also report the payload if the maps are already available.

Report stopping histograms, failures, minimum, median, mean and maximum extra bits per phase including any failures, comparisons against adding three uniform bits at every endpoint, and the original phase 100. Independently parse actual binary payloads, check enclosure and strict decisions using integer or rational endpoint distances and exact comparisons. Reject truncation, trailing bits and impossible equality declarations. Test ties, clipping and pass exhaustion on separate constructed inputs. Preserve any failures. No claim of optimality, real-world compression, recovery of individual increases, or a format for rendering.
