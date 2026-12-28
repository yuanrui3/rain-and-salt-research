# Average mistakes under independent timing

Use the [two sequences and interval](PulseMenu.md), exact inputs and pre-choice messages. Instead of worst-case error, minimize the expected number of wrong timestamps out of 541. A decoder may emit arbitrary sequences. It knows the actual pulse time. Use K deterministic messages, potentially unused.

1. Draw q and t independently and uniformly on the continuous interval. Require measurable encodings. Derive a sharp lower bound and an attaining encoder for each K.
2. Use the N menu centers and sample q uniformly from the N + 1 subinterval boundaries, independently of the uniform choice index. Derive the optimum even for noncontiguous groups and arbitrary decoder output. Evaluate N = 2000 and K = 1, 2, 16, 256, 512, 1024, 2000, 2001. Report exact expectations for both models. Compare to the smallest K with expectation at most one wrong timestamp. The two uniform laws apply to threshold time, not initial heat.

Check the discrete solution with a dynamic program over all contiguous intervals and independent unrestricted partition enumeration for N = 1 through 7, all K through N + 1. Compute partition costs by counting the two branch votes for every choice. Require agreement on each case. Check the continuous formula using rational integration over a proposed optimal partition and a bound on convergence of the discrete expectation for fixed K. Retain discrepancies. Do not estimate a real distribution of actions or infer image errors.
