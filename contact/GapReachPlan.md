# Can clipped shifts alone attain the conflict bound?

Before testing, fix T=2…64, N=4T, R=T, D=1, M=2T. Use T ascending inputs 2i, starting at zero. Try constant outputs M+R and M−R+T−2, plus one ramp per edge k=1…T−1 with output M+clamp(x−2(k−1),0,2). Expect a minimal conflict of size T+1. Removing the high, low or kth ramp should allow offsets i−1, i or i−[i≥k] from M respectively.

Construct all functions by literal unit clipped shifts and compare full tables against the formulas. Check membership by independent closure through T=4. Require full rejection and every deletion feasible by propagation and direct witness inequalities. Independently enumerate reachable transcript states through T=5. As controls insert all intermediate inputs or use D=2 at stride two. Require both controls feasible. No empirical error model, holdout use or production claim. Preserve any failure.
