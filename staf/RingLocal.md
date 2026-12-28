# Did one large error hide smaller changes elsewhere?

No. The [six panels](RingSites.md) reuse 16 registered locations. In every one of the 96 site comparisons, the vertical lamp's reference-to-neural brightness ratio was strictly inside the range already spanned by the four ring lamps **at that same site**. No ratio came within 10⁻¹¹ of either endpoint.

For positive signals let m and M be the minimum and maximum reference-to-neural ratios at a site. The smallest relative error permitting equality with a free shared gain is

    tanh((log M − log m)/4).

This is the [gain interval formula](RingTilt.md) in log coordinates. Adding an interior ratio cannot change the threshold. This holds even before taking a maximum over sites. The pooled range is unchanged too. With gains fixed, the threshold is the largest |ratio − 1|/(ratio + 1), also attained at an endpoint.

| Updates | History | Vertical ratios outside local range | Smallest margin inside panel range |
|---|---|---:|---:|
| One | AB | 0 | 0.0000478470 |
| One | BA | 0 | 0.000214598 |
| Four | AB | 0 | 0.0000524015 |
| Four | BA | 0 | 0.000294977 |
| Continuous | AB | 0 | 0.0000539029 |
| Continuous | BA | 0 | 0.000317529 |

The last column uses the pooled four-lamp range and raw ratios. Median and maximum increases were zero in every panel. There were no hidden increases. Site 9, indexed from zero in the original UV order, was the unique maximum under independent site gains in all six panels with either lamp set. Repeated comparisons at those sites do not establish how frequently this happens elsewhere.

[Plan](RingLocalPlan.md) · [Logarithmic and interval checks](ring_local.py) · [Results](ring-local.txt)

[Changing one parameter at a time](RingSwap.md) reveals a difference between normal and roughness comparisons.
