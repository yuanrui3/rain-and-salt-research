# What a height texture loses when a mark dries

**Precision cannot recover every change in a shading normal.** At twelve seconds the unstamped patch was clear. A stamp applied nine seconds earlier still affected 56 of the 221 sites. We supplied the undisturbed normals and tried to save just the change. With the analytic material, the best possible height differences missed more than twice as much of the slope change in RMS as a 214-byte code storing the two slope components directly.

[Protocol](Plan.md) · [Original film and intervention](../contact/README.md) · [All scores](scores.txt) · [Projection and stream code](edge_code.py)

## A limit that survives a change of stencil

The four changes in height around any grid square sum to zero. The slope change inferred from a shading material can go around a square without summing to zero. We split the sampled changes into the closest height differences and a perpendicular remainder. Its squared length as a fraction of the total is the **cycle share** below. This is the minimum fraction of squared slope error left by **any** height map decoded with these differences, relative to predicting no change.

With east and north slopes attached to the edges **leaving** each site, this share was 25.98% at twelve seconds. Attaching them to the edges **entering** the site gave 16.02%. Both assignments include every nonzero slope change. Neither treats the boundary as periodic. In both, the unrestricted height error exceeded Direct’s. The ratios were 3.31 and 2.60. The same inequality held at eight seconds. It also held separately at every other nonzero time for each of the three materials. The zero cases tied.

| Time | Edges | Cycle share | No change | Best height | Direct | Cosine | Split | Height |
|---|---|---|---|---|---|---|---|---|
| 12 s | out | 25.98% | 8.1559 / 11.1261 | 4.1572 / 5.6709 | 1.2565 / 1.7152 | 1.2802 / 1.7478 | 1.1199 / 1.5290 | 4.1584 / 5.6726 |
| 12 s | in | 16.02% | 8.1559 / 11.1261 | 3.2648 / 4.4549 | 1.2565 / 1.7152 | 1.2297 / 1.6787 | 1.2397 / 1.6926 | 3.2668 / 4.4576 |
| 8 s | out | 21.73% | 10.8432 / 14.7799 | 5.0551 / 6.8932 | 1.4067 / 1.9191 | 2.0088 / 2.7417 | 1.6061 / 2.1922 | 5.0578 / 6.8969 |
| 8 s | in | 18.32% | 10.8432 / 14.7799 | 4.6416 / 6.3313 | 1.4067 / 1.9191 | 2.0422 / 2.7874 | 1.9526 / 2.6651 | 4.6462 / 6.3375 |

Each pair is **slope RMS / normal vector RMS**, both multiplied by 1,000. Slopes use 412 edges. Normal error uses Euclidean vector length at each of 221 sites after restoring the unstamped slopes and normalizing. The best height minimizes slope error alone. Its normal error is an observation, with no optimality guarantee. Each row uses the analytic material.

![Ten site maps at twelve seconds. The unquantized height fit leaves a larger normal error than the three 214-byte streams under both assignments.](spatial.svg)

## Is it worth coding the two components separately?

Direct stores the slopes, Cosine transforms each axis separately and Split transforms the slopes into gradient and circulation coefficients. Each uses four bits per coefficient and two float32 peaks, 214 bytes in total. Height saves only gradient coefficients at seven bits each with one peak, using 197 bytes. Spending its spare 17 bytes on more height precision still cannot beat the unrestricted height fit.

The [decision rule](Plan.md#decisions-and-checks) required Split to beat **both** alternatives of the same size under both assignments. It failed for the primary analytic material. At twelve seconds Split won on outgoing edges, but on incoming edges Cosine had lower error than Split (1.2297 versus 1.2397 in the table). The neural material gave the same ordering. The fitted table favoured Split on both assignments.

| Seconds | Outgoing slopes | Incoming slopes |
|---|---|---|
| 2, 14, 16 | Zero effect, all tied | Zero effect, all tied |
| 3, 7, 8 | Direct wins | Direct wins |
| 10 | Split wins | Direct wins |
| 12 | Split wins | Cosine wins for analytic and neural, Split for the table |
| 13 | Split wins | Split wins |

The winner in each column has the smallest slope RMS among the three equal-size streams. Unless distinguished, all materials agreed. We used each material’s own two uncompressed branches as its target. These comparisons measure loss in storage, without ranking the accuracy of the materials. Times share one trace. Seven and eight seconds even give identical inputs. There is no estimate of a success rate on new surfaces.

## Reproduction and limits

From the repository root run the following in order.

```sh
python -B hodge/test_edge_code.py
python -B hodge/check_writer.py
python -B hodge/test_trace.py
python -B hodge/trace.py
python -B hodge/report.py
python -B hodge/figure.py
python -B hodge/test_article.py
```

The [independent writer](check_writer.py) uses net inflow at vertices, signed sums around faces and the known eigenvalues of the rectangular grid. It matched the bytes of all four streams for each of 54 inputs. The [second reconstruction](test_trace.py) reads bits separately, pins a corner to solve for the best heights and sums the errors by site. The [replay](trace.py) checks one, two, four and eight subdivisions with the original scalar reference. The [report check](report.py) inspects the printed scores. The [article check](test_article.py) verifies the table and material rankings. The [figure](figure.py) uses one square-root colour scale across both rows and checks each map against its normal RMS.

This test uses a common unstamped surface, a known clock and fixed coordinates. It omits storage of the base state, indices and the decoder. It is a coding experiment on a synthetic material. It cannot determine a game’s installed size, GPU cost, physical relief or visibility in motion. Sampling alone can create circulation. The bound concerns one specified operation on a grid and does not rule out a nonlinear decoder with a single input channel.
