# What if neither normal map is free?

The [earlier stamp comparison](Results.md) gave the decoder the exact unmarked normal at each site. Its 214 bytes described a change in slope. Here we budget for both branches, including the border, and ask whether the representation that best preserves their difference also preserves the individual normals. This is a retrospective extension on a known synthetic trajectory. Freeze the protocol before comparing the new reconstructions. Do not use held-out data or tune on these results.

## Inputs and budget

Use the same 221 sites, two branches in omission then stamp order, all nine times and each material's own full precision output from [the replay](trace.py). Use all three spatial codes Direct, Cosine and Split with both outgoing and incoming assignments. Evaluate separately at every time. The primary comparison uses the analytic material at 12 seconds with Split and outgoing edges. Retain the 8 second check and every other result including exact ties. These are repeated measurements of one example.

At each site express the two unit normals using two pairs of coordinates. Code each resulting two-component field with the existing four-bit [spatial writer](edge_code.py) on 208 east and 204 north components. Encode the remaining 13 east and 17 north components separately, in the same order as the grid, using the same four-bit scalar packer and one binary32 peak for each block. The omitted row or column is last for outgoing, first for incoming. Cost per field is 214 + (4 + 7) + (4 + 9) = 238 bytes, hence **476 bytes per pair**. Count the two pad nibbles per field. Store no full-precision base, support, scales outside the stream or per-site frames. The decoder knows dimensions, coordinate system, codec, assignment, time and material identity. It receives exactly two payloads in fixed order. No adaptive mode switching.

## Five ways to form the two fields

Let a and b be the two normals, k = (0,0,1), and P take the first two components. Inputs lie strictly in the upper hemisphere. Define slope S(n) = −P(n)/n_z with inverse normalize(−x,−y,1), and the north chart L(n) = −P(log_k n) with inverse exp_k(−x,−y,0). Use radians.

1. **Separate** stores S(a), S(b).
2. **Coupled** stores their arithmetic mean and the signed half difference, (S(b) − S(a))/2. Recover the coordinates by subtraction and addition.
3. **Chart** stores L(a), L(b).
4. **Linear** stores the arithmetic mean and half difference in L, with the same recovery as Coupled.
5. **Arc** stores L(m) for m = normalize(a + b) and −P(T_{m→k} log_m b). T transports the vector along the shorter great circle. Recover the midpoint from its decoded chart, then transport the decoded second vector back from k to that recovered midpoint. Apply exp there with opposite signs, negative for omission and positive for stamp. The original midpoint is unavailable to the decoder.

For unit p,q and a tangent vector v, exp_p v = cos(r)p + sinc(r)v where r is its length and sinc(r) = sin(r)/r with limit one. To obtain log_p q, scale the unit tangent toward q by atan2(length of p cross q, p dot q), using zero for coincidence. For transport use v − (v·q)(p+q)/(1+p·q) from p to q. This maps the great-circle velocity at p to the velocity at q and fixes the perpendicular direction. See [Lou et al., supplementary Table 3](https://proceedings.neurips.cc/paper_files/paper/2020/file/cbf8710b43df3f2c1553e649403426df-Supplemental.pdf#page=16) for sphere operations and [Cigolle et al.](https://jcgt.org/published/0003/02/01/) for the different problem of independent unit-vector coding. We test paired responses with spatial quantization. We make no priority claim for the geometry or transforms.

## Decisions

For decoded errors e₀ = â − a and e₁ = b̂ − b use the mean over sites, taking squared Euclidean lengths. Report endpoint RMS E across both branches, response RMS D of e₁ − e₀ and common RMS C of (e₁ + e₀)/2. Verify E² = C² + D²/4. This identity concerns the arithmetic mean of the vector errors, irrespective of the coordinates used. Distinguish a lower D at the cost of a higher E from improving both. Compare unrounded RMS with an absolute tie tolerance of 10⁻¹².

To distinguish getting the size of a change right from getting its direction right, split D² as well. At each site let x = b − a and y = b̂ − â. Write r and s for their lengths. Expanding the dot product gives ‖y − x‖² = (s − r)² + rs ‖y/s − x/r‖². The second term is zero when either length is zero. With unit normals, r is twice the sine of half the angle between branches. The first term measures error in the length of the chord, the second measures disagreement in its direction. Archive both means and check that they sum to D². This diagnostic does not change the decision.

The primary hypothesis is that **Arc reduces D without increasing E relative to Linear**. Both methods already separate a common field and a change. An equal D, higher E, any nonpositive decoded z, or failure to decode in the primary comparison prevents a positive decision. Do not count gains over Separate alone as evidence for transporting on the sphere. Report separately Coupled versus Separate, Chart versus Separate and Linear versus Chart. Give both signs and values in the primary case. Tabulate the same comparisons at 8 seconds, retain all 810 rows (270 per spatial code) and count wins, ties, losses and invalid reconstructions over the 53 other time, material and assignment combinations for Split, and all 54 each for Direct and Cosine. No independent-sample inference. Do not clip, discard or repair a failed row. Flag a singular transport denominator at or below 10⁻¹² and a zero midpoint as invalid.

## Checks and scope

Check exact recovery without quantization, coincident inputs, branch exchange, rotating a non-axis-aligned pair, border impulses, constant fields, both assignments, byte lengths, malformed payloads, unit outputs, no-action controls and one file-level replay by a separate implementation. Verify transport against a rotation, the Arc half-angle against an independent triangle calculation and the three metrics against direct component sums. For the file replay, read packed four-bit fields independently and reconstruct all five primary predictions from bytes. Preserve the existing scoring reference.

Both branches must be available at encoding. This diagnostic is suitable for paired replay evidence. An interactive player need not have the unchosen branch available. We measure neither game install size, GPU timing, perceptual visibility nor behavior on a new surface.
