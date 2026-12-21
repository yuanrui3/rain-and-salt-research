# Smallest ordered code under a fixed error limit

The [study](Plan.md) compresses one number supplied to a patch, shared by 16 sites. It does not store a separate normal per site. Given the frost index and coverage, the original model still computes all 16 normals and roughness values. The goal is to spend fewer bits on that index while controlling what changes between two visits.

## Why a consecutive partition?

An ordered code lets the encoder compare an input with increasing integer boundaries. It also preserves weak ordering of the reconstructed frost values. A material channel can still change nonmonotonically. No argument below assumes that a smaller change in frost gives a smaller change in the output.

Make a Boolean matrix B. Entry B[i,r] says whether storing index r instead of i is allowed. We compare the outputs of a fixed model with itself. The [coverage bound](Coverage.md) allows one evaluation per index at full coverage. Require all 16 sites and both channel errors to pass. Setting B[i,i] to true follows from zero reconstruction error.

For representative r, let [Lᵣ,Uᵣ] be the longest unbroken run of true values containing row r in column r. A consecutive bin [a,b] can use r exactly when

    Lᵣ ≤ a ≤ r ≤ b ≤ Uᵣ.

A separate island of true rows cannot help because the bin must contain r and all intervening indices. For example, if column 2 accepts rows 0, 2, 3 but rejects 1, a bin using 2 may cover rows 2 and 3. It cannot reach row 0.

## Why the minimum is global within this class

Let D[j] be the fewest bins covering indices 0 through j−1. Set D[0] = 0. For each possible final index b, minimize

    D[b+1] = min (D[a]+1)

over all feasible last bins [a,b]. Any valid partition has one such last bin. Removing it leaves a feasible prefix. Conversely, appending it to an optimal prefix yields a valid partition. Induction proves the recurrence. To break ties, choose the smallest start a and then the smallest representative r. Backtracking gives an explicit code. This proof excludes disjoint bins, arbitrary new output vectors, variable-length codes and decoders that choose representatives after seeing the coverage.

[Prefix and suffix programs](partition.py) use different tests for a legal bin. The suffix program intersects all accepted column sets from a through b and tests whether any remaining column lies in that bin. The [small-case oracle](test_partition.py) enumerates every partition for each Boolean matrix with a true diagonal through size four, then checks additional larger invented examples. The optimum is conditional on the numerical feasibility matrix. The distance tolerance in the plan is a consistency check, not an interval proof for every floating-point operation.

## Storage conventions

The stream starts with the number K of bins in one byte, followed by K pairs of one-byte inclusive upper bounds and one-byte representatives. The first bin starts at zero. Each subsequent bin starts one above the previous upper bound. Input ordering recovers each index location. We store the bin number in w = ceil(log₂ K) bits, least significant bit first, with zero padding only at the end. When K = 1, w = 0.

Against N original bytes, let H = 1 + 2K. A strict saving requires

    H + ceil(Nw/8) ≤ N − 1,
    N(8−w) ≥ 8(H+1).

For w < 8 the first saving occurs at ceil(8(H+1)/(8−w)). For w = 8 it never occurs. The [stream check](test_storage.py) packs and decodes actual bytes on both sides of this boundary. It assumes a single shared table and a known reading count. An implicit uniform code can omit the table entirely. A minimal number of bins need not give the lowest storage cost for a short record.

## Scope of the guarantee

The two histories may have different coverage. What must stay fixed is each history's coverage before and after compression. A numerical guarantee on two endpoints yields a sufficient guarantee for their difference. The converse fails when errors cancel. For scalar errors eᵢ, the largest pairwise difference is max eᵢ − min eᵢ, which can be smaller than twice the largest absolute error. This is why failure of the endpoint budget cannot settle the best code designed directly for a signed response.

The [two-state check](test_state.py) starts with 1.61 and 1.62 mm of ice, both at rime fraction 0.8. All three original bytes agree at (255, 41, 173). After the same half hour with zero air and water temperature, solar input 0.5, clear sky, no wind or rain and no deposition, the [continuous solver](../transition/cell.py) removes 56/85 mm from both. Each retains rime fraction 0.8 exp(−0.315). Packing now gives (218, 24, 81) and (220, 25, 82). A decoder given only the original bytes and the common weather must give the same answer for both. Even the original three channels are insufficient for exact continuation. This constructed collision is independent of the proposed compression.
