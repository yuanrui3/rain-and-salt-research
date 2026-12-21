# When the same bytes give different normals

**In 26 of 162 comparisons the two encoders produced identical payloads but the two decoders reconstructed different normal maps.** In all 26, using the spherical decoder made the individual endpoints slightly more accurate and the signed effect of the stamp slightly less accurate.

This [retrospective check](DecoderPlan.md) uses the [same drying film](PairResults.md) and the same 476 bytes per pair. We already knew the matched rankings and had compared bytes by material and time. The question here is which changes survive when only one part of the method varies.

## What changed in storage?

The two encoders start from the same pair of unit normals at every site. Linear averages coordinates in a fixed chart centred on the vertical. Arc finds a midpoint on the sphere and transports the half step back to that chart. Each stores a common field and a change field. Before encoding, we compare these fields componentwise. After decoding we compare the reconstructed normals componentwise. Both tests use a largest absolute difference of 10⁻¹² or less for agreement. The byte comparison is exact.

| Fields before quantization | Stored payload | Reconstructed normals | Comparisons |
|---|---|---|---:|
| Agree | Identical | Agree | 90 |
| Agree | Identical | Differ | 24 |
| Differ | Identical | Differ | 2 |
| Differ | Scales differ | Differ | 46 |

All 444 bytes of packed coefficients and padding agreed in every comparison. The only differences occurred among the 32 bytes storing the eight scales. The 24 cases with matching fields but different normals used the analytic material. The two cases where quantization erased a field difference used the fitted table. The decoder rule is shared information outside the payload.

At eight seconds, the analytic outgoing Split example had a maximum coordinate difference below 10⁻¹⁷ before encoding. The payloads matched exactly. The largest normal component difference after decoding was 2.452 × 10⁻⁶. At twelve seconds, the primary case, the corresponding difference was below 10⁻¹⁵. The original tie stands.

## Hold one factor fixed

Read each payload with both decoders. The cross combinations deliberately reinterpret the fields. For each row, switch the named factor from Linear to Arc. Lower endpoint error means more accurate individual normals. Lower response error means a more accurate difference between the two branches. The entries count comparisons, using the original RMS tolerance of 10⁻¹².

| Change | Both lower | Endpoint lower, response higher | Endpoint higher, response lower | Both higher | Both tied |
|---|---:|---:|---:|---:|---:|
| Both factors | 0 | 72 | 0 | 0 | 90 |
| Decoder on Linear bytes | 0 | 72 | 0 | 0 | 90 |
| Decoder on Arc bytes | 0 | 72 | 0 | 0 | 90 |
| Bytes under Linear decoding | 13 | 7 | 1 | 25 | 116 |
| Bytes under Arc decoding | 13 | 7 | 1 | 25 | 116 |

![Changing the decoder reduced endpoint error but raised response error in 72 cases. The much smaller scale changes went in all four directions.](decoder.svg)

Switching the decoder alone reproduced the matched signs in every case. Switching only the payload gave mixed directions. Under either decoder the largest absolute change due to the payload was below 7.2 × 10⁻⁹ RMS for both measures. All 648 reconstructions were valid. These are repeated measurements from one synthetic trajectory. The test does not measure a visible difference, game performance or savings in installed size.

## A geometric test for agreement

At one site let u and v be the decoded two-dimensional coordinates after undoing the common sign convention, before reconstructing the normals. Let k be the vertical unit vector. The two rules agree on **both** normals exactly when u and v are collinear, including a zero vector, provided ‖u‖ + ‖v‖ < π. The maximum sum here was below 0.104 radians.

If the two steps lie on one line, both constructions follow the same meridian by signed angles that add or subtract. Conversely suppose u is nonzero and v has a nonzero component perpendicular to u in the horizontal plane. The Arc decoder rotates along the meridian of u. This rotation leaves the perpendicular component unchanged. Under Arc the perpendicular components of the two normals therefore equal ±sinc(‖v‖) times that component of v. Under Linear the factors are ±sinc(‖u ± v‖), with the corresponding signs.

Here sinc(t) = sin(t)/t with value one at zero. It decreases strictly up to π because sin(t) − t cos(t) starts at zero and has derivative t sin(t). Agreement would require both ‖u + v‖ and ‖u − v‖ to equal ‖v‖. Adding the squared equations forces ‖u‖² = 0, a contradiction.

For each source of bytes, all 90 tied cases had identical or zero coordinate vectors at each site. In each of the other 72, the maximum absolute two-dimensional determinant exceeded 0.000045. Exact and tolerance-based classifications agreed on these maps. This criterion explains when a decoder choice can matter. It does not predict which decoder has smaller error.

## Checks

The [crossing](decoder_cross.py) verifies the matched errors against the archived scores. In [the table of all cases](decoder.txt) the first letter names the encoder and the second the decoder. Area denotes the maximum absolute determinant over sites. The [independent audit](decoder_audit.py) reconstructs every payload, applies separate spatial and angular formulas, and recomputes errors and signs. [Controls](test_decoder_cross.py) cover both borders, both meridian cases, branch exchange, corrupted records and every individual byte position.
