# How much can pairwise checks miss?

For the [four-case forecast](RobustPlan.md), suppose each arrival reading can move by at most r and the response can change by at most L per unit reading. Even with a best-case fit for each night, checking only disjoint pairs can underestimate the unavoidable error. The largest possible underestimate in the **four-case mean** is at most Lr/4. The example below attains that bound, so the coefficient 1/4 cannot be reduced uniformly.

## Why the seven lower bounds suffice

The continuous prediction problem reduces to four nonnegative allowances eᵢ minimizing their sum, with eᵢ + eⱼ ≥ wᵢⱼ. The dual places nonnegative weights on the six edges, with total incident weight at most one at each vertex. It maximizes the weighted edge demands. Ordinary linear programming duality applies because both problems are feasible and the objectives are bounded.

Consider an extreme dual solution. An edge of weight one excludes all other incident edges. In the remaining graph of strictly fractional edges, every degree-one vertex has slack. A tree component therefore admits a small alternating change along a path between two leaves, in either direction. An even cycle admits the same perturbation around the cycle. Either would contradict extremality. A connected component with more edges than vertices also admits a nonzero perturbation preserving every incident sum, by linear dependence of the incidence columns.

The only remaining possibility is a single odd cycle, potentially with trees attached. With a tree attached there is a leaf, so one vertex is slack. The number of edges equals the number of vertices. Preserving just the tight sums again leaves a nonzero perturbation. Thus all vertices are tight on an odd cycle and its edge weights must all equal 1/2. With four vertices this is a triangle. An ordinary matching can be completed to two disjoint edges without decreasing its score. This gives exactly the three pairing scores and four triangle scores used in the experiment.

## Where the excess comes from

Order a candidate triangle by target value, y₁ ≤ y₂ ≤ y₃. Put dᵢⱼ = dist(Iᵢ,Iⱼ), the minimum separation of the two admissible reading intervals. If any edge demand is zero, half the sum of all three demands is at most the largest edge. Otherwise each demand equals its target gap minus Ldᵢⱼ. The best disjoint pairing includes an option using edge 13, so the triangle's advantage before dividing by four is at most

    (w₁₂ + w₂₃ − w₁₃)/2 = L(d₁₃ − d₁₂ − d₂₃)/2.

Join a closest pair from intervals 1 and 2 to a closest pair from 2 and 3. The two points chosen in interval 2 are at most its diameter apart. Hence

    d₁₃ ≤ d₁₂ + diameter(I₂) + d₂₃ ≤ d₁₂ + 2r + d₂₃.

Dividing by four proves the bound. Only the uncertainty on the case with the middle target is needed in this argument. A strict excess requires two different closest points there. In particular the middle interval must extend between separated outer intervals. Merely having many equal readings cannot force a triangle advantage.

## A sharp example at the primary scale

Set L = 1, r = 1/512 and t = 2r. The four arrival readings are (0,t,2t,1) and their response targets are (0,t,2t,2t). The first three demands are t and the others vanish. A disjoint pairing gives t/4. The triangle forces 3t/8 and assigning t/2 to each of the first three cases attains it. Their difference is 1/2048, or Lr/4. These are invented numbers. They give no frequency for the effect in the simulations.

The [test](test_triangle.py) checks all 65,536 ordered choices of four reading and target pairs on a small rational grid, including clipped intervals. It evaluates the four possible triangles directly without running a trained model.
