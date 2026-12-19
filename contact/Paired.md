# Can all four lights share a normal?

## Design before calculation

Use only invented calibration observations. Keep the surface and camera fixed. Use four unit lights proportional to (3,0,4), (−3,0,4), (0,3,4), (0,−3,4) in that order. The secant box lies inside [−1,1]² so all four lamps are front-facing. No shadows, specular component, change during capture or additive offset. Allow one unknown positive diffuse gain. No real calibration or evaluation lights are selected by this test.

Write k = gain / (5 √(1+p²+q²)). Require each observed intensity to lie in its closed interval. The model gives k times (4−3p, 4+3p, 4−3q, 4+3q). Use strictly positive interval endpoints. Compare feasibility with separate nuisance scales for each opposing pair to feasibility with a common scale. Return the complete common k interval and a witness when feasible. Infeasibility challenges the assumptions jointly. Feasibility cannot identify a unique material or imply constancy across time.

Use all four-slot strings drawn from [1,1], [2,2], [4,4], [1,2], [2,4]. Use three slope boxes, namely the full square, the singleton origin and [0,1] × [−1,0]. Compare exact projection onto k with vertex enumeration in (k,kp,kq) by independently solving triples of boundary equations and testing all inequalities. Require equal extrema or equal rejection, inclusion in the separate-pair decisions and validation of every returned witness. Count joint passes, additional rejections and separate-pair failures by box. Check intensity scaling, axis exchange, singleton intersections, negative or zero input, missing readings, invalid bounds and slope limits. Retain every outcome. Withhold interpretation on any mismatch.

This diagnostic uses calibration lights only. Never filter an evaluation set by its withheld response.
