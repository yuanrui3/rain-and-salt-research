# Can a fixed window certify a trajectory with unequal limits?

Extend GapUnequal.md. Keep radius one, domain 0…2 and limits one or two. Hypothesis: for every length T ≥ 3 there are incompatible signals whose every proper contiguous subwindow is feasible, even when unequal limits occur only on the first and last transitions. This concerns ordered signals with candidate-dependent timing. It is not an assertion that the calibration system realizes these limits.

Use x=0,y=2 initially. Alternate (1,0),(0,1) at internal indices starting with (1,0). At the last reading use (0,2) after (1,0) or (2,0) after (0,1). Use (A,B)=(1,2) initially, (1,1) between internal points, and (2,1) on a final edge into (0,2) or (1,2) into (2,0). Try constant reading one on the longest prefix and zero on the internal part of the longest suffix with last reading one. As controls swap the final limits and separately relax all steps to two.

Check T=3…128 with endpoint propagation and an independent direct reading-state automaton. Verify both proposed witnesses explicitly, every proper subwindow by restriction, and both controls. Through T=8 compare actual counts by enumerating all reading strings. Preserve any failures. Distinguish memory measured by longest necessary window from storage for a streaming check.
