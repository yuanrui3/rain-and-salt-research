# A tighter physical limit can rule out the record itself

[Plan](ContactRatePlan.md) · [All 4,356 sets](contact-rate.txt) · [Calculation](contact_rate.py) · [Independent reachability check](test_contact_rate.py)

We limited how quickly the true hit minus miss height could change after contact ended. At 40 µm/s, with calibration drift up to 1 µm/s and no reset, **90 of 121 conditions became inconsistent**. Only one of 110 previously ambiguous conditions gained a definite answer. It indicated censoring. The observations forced a response above threshold within the last three seconds.

The 121 conditions cross eleven synthetic records with eleven residual allowances. Several share the same contrast. These counts illustrate assumptions about a sensor and a surface. They cannot estimate a real recovery speed.

## Continuous calibration with drift up to 1 µm/s

| Physical limit in µm/s | Definite to inconsistent | Ambiguous to inconsistent | Stayed definite | Became definite | Stayed ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 11 | 93 | 0 | 2 | 15 |
| 5 | 11 | 92 | 0 | 0 | 18 |
| 10 | 11 | 91 | 0 | 0 | 19 |
| 20 | 11 | 88 | 0 | 0 | 22 |
| 40 | 10 | 80 | 1 | 1 | 29 |
| 60 | 5 | 40 | 6 | 0 | 70 |
| 80 | 0 | 0 | 11 | 1 | 109 |
| 120 | 0 | 0 | 11 | 0 | 110 |
| free | 0 | 0 | 11 | 0 | 110 |

The sole new decision at 80 µm/s instead located the last resolved sample at second 9. The [two examples](ContactRateEdge.md) use the same recorded return with different residual allowances. The archive also gives the fixed calibration and reset controls. N means never resolved, a digit gives the last resolved second, C means censored and a dash means inconsistent. Concatenated labels are alternatives.

## Why the decision procedure is exact

Use one potential for each true contrast, one for each **negative** offset, and a reference potential set to zero. Then every bound in the plan takes the form v − u ≤ w. An edge from u to v with length w records it. A negative cycle contradicts feasibility. Otherwise shortest distances from any node supply feasible potentials by the triangle inequality, translated to set the reference to zero. All nodes are connected through finite bounds. In particular the shortest distance from u to v is the attainable maximum of v − u. The implementation uses a finite sentinel of 10⁸, well above every simple path here.

Start at second 12. If either sign can exceed 10 µm, record the corresponding label. Then require this second to be quiet before checking the preceding one. For each new edge, a shortest path either avoids it or uses it once, unless a negative cycle appears. A negative cycle stops the search for earlier labels. If every second through 2 can be made quiet together, include never. A calibration reset deletes only one offset constraint. The physical rate still applies across that second.

With integer bounds all attainable extrema above have integer witnesses. This includes a strict exceedance because the maximum itself is attainable. The independent test tracks all integer contrasts as bit sets at each possible offset. A forward pass enforces the history and a backward pass requires quiet later samples. The two methods agreed on every outcome set. The unrestricted labels also matched the [earlier analysis](ContactSlewDecision.md). These checks concern scheduled readings. A [return between samples](Between.md) is a separate question.

[What if each distinct series counts once?](ContactRateMultiplicity.md)
