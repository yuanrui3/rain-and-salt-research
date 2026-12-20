# A lower bound survives the roughness transformation

Does ambiguous thickness necessarily leave any ambiguity in the [synthetic surface](Plan.md)? For the analytic roughness used here the answer is yes, provided both final masks are shared across histories and the losses act equally on the two branches at a site.

At one fixed site let z denote numerical film depth in millimetres. For 0 ≤ z ≤ 1, including the dry default, the [analytic formula](reference.py) reduces to

    R(z) = 0.09 + z [0.42 + 0.16 d(z)]
    d(z) = 0.68 tanh(k + 1.8 z) + c.

Here k is fixed by the waves and |c| ≤ 0.22. Thus |d| ≤ 0.90, so the detail clamp never binds. The bracket lies in [0.276, 0.564] and is nondecreasing. Roughness stays in [0.09, 0.654], so its clamp also never binds. For b ≥ a ≥ 0 within range,

    R(b) − R(a) ≥ 0.276 (b − a).

Now compare two histories. Write Δz for stamped minus unstamped depth at the site and ΔR for the corresponding signed roughness difference. If both branches are wet, the common loss cancels in Δz. If both are dry, Δz is zero. In either case its change across histories is zero. If exactly one branch is wet, the other is dry in both histories and the bound above applies directly to the wet branch. Therefore, using the all-site RMS norm,

    ||ΔR₁ − ΔR₂|| ≥ 0.276 ||Δz₁ − Δz₂||.

In the [two-zone study](ZoneResults.md) with both exact totals, the continuous physical separation reaches √(73/18122) mm. At least one of those two histories must therefore incur at least 0.138 √(73/18122) RMS roughness error (about 0.00875866) under any shared deterministic prediction. This bound uses the physical extremum. The [paired appearance check](Appearance.md) instead evaluates the original finite examples, including a continuous witness with half that physical separation.

The converse need not follow. When both branches stay wet, a nonlinear R can change its signed response even if Δz is fixed. The argument supplies no corresponding guarantee for vector normals, learned approximations or pixel visibility. The coefficient comes from this specific synthetic material. A [numerical check](test_roughness_bound.py) compares both implementations at 257 depths per site and verifies the conversion from the exact physical bound. The proof covers intermediate depths.
