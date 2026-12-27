# How much ice can be discarded under a known thaw?

The current shading inputs saturate at 1.6 mm, but preserving them at every minute of a subsequent 184-minute thaw required up to **12.520 mm** of initial depth range. In the cold control the original 1.600 mm cap sufficed. This calculation asks how far the range must extend before we can clip every deeper state. It leaves all shallower depths and rime values unchanged.

| Initial rime | Exact, continuous (mm) | Exact, ten-second (mm) | One level, continuous (mm) | One level, ten-second (mm) |
|---|---:|---:|---:|---:|
| 0 | 12.520 | 12.520 | 12.431 | 12.431 |
| 0.5 | 12.511 | 12.511 | 12.426 | 12.426 |
| 1 | 12.502 | 12.503 | 12.421 | 12.422 |

Each column requires one cap for all 26 synthetic thaw rows at the stated starting rime. The candidate spacing is 0.001 mm. A simple conservative rule adds the largest cumulative positive heat input to 1.6 mm and rounds up. That gave 12.616 mm. Using the byte thresholds instead saved less than 0.2 mm even at one level of tolerance.

## Reconstructing the bound

For sufficiently deep ice, subtracting the accumulated heat gives depth directly. All starts still frozen at a given minute share the same rime under the same forcing. At that minute, each unrounded signal is a fully saturated amplitude multiplied by a monotone smoothstep of depth. For saturated byte b and tolerance t, require a raw signal of at least b − t − 0.5. A nonpositive requirement costs no depth. Otherwise invert smoothstep at the required fraction of the amplitude, multiply by the channel scale and add cumulative heat. Take the largest required initial depth over channels, times and forcings, enforce the 1.6 mm minimum, and round upward.

Every selected cap and its tested predecessor stayed frozen. Any deeper state lies between the cap response and the saturated response. At every thaw cap the preceding grid point failed at minute 184 on event index 18. Its frost byte was 37 against 38 for exact agreement, or 36 against 38 for one level. A lower cap cannot repair that miss. At this positive warming rate a smaller starting depth gives no more frost while frozen and gives zero after melting.

At the selected thaw caps coverage agreed exactly. Peak roughness and normal-component gaps at the cap were zero for exact input matching and one level for the relaxed test on both materials. The [independent search](test_patch_cap.py) uses scalar paths starting at 20 mm and binary search over the depth grid. The closest checked rounding margin exceeded 0.00001 byte levels in thaw cases. The forcing envelope and starting rime are known here. This calculation does not cover unforeseen warming or repeated saves. A [finite grid comparison](PatchRange.md) asks how many restart states the retained range needs.

[Plan](PatchCapPlan.md) · [Calculation](patch_cap.py) · [Results](patch-cap.txt)

Rows give weather, solver step in seconds, rime, tolerance, conservative and selected caps in micrometres, peak coverage and frost gaps, peak roughness and normal-component gaps for neural then analytic shading, first failed predecessor minute and event index, deep and predecessor input bytes and the smallest rounding margin. A missing predecessor uses six −1 entries.
