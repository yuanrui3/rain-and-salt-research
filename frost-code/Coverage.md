# Why full coverage is the worst case for this readout

The [frozen material](../materials/ice.py) takes the coverage value g after computing its correction from location and frost. For input f in [0,1] it outputs

    n(g) = normalize((g s, 1)),    r(g) = 0.09 + g a,

where s is the two-component full-coverage slope and a is the full-coverage roughness increment. The clipped correction has each component in [−1.5,1.5]. Thus ‖s‖ ≤ 0.14 × 1.5 × √2 < 1 and 0 ≤ a ≤ 0.66. The final roughness clamp never activates. At any one site, comparing two frost inputs with the same coverage multiplies the full roughness difference by g.

For slopes s and v write A = s·s, B = v·v, c = s·v, t = g². The cosine between the two normals is

    (1 + tc) / √((1 + tA)(1 + tB)).

Its derivative in t has the sign of

    −‖s−v‖² + t [c(A+B) − 2AB].

Set h = √(AB). The bracket is at most h‖s−v‖² because the difference between the upper bound and the bracket equals (h−c)(A+B+2h) ≥ 0. Since th ≤ 1, the cosine cannot increase with coverage. Squared chord distance equals two minus twice that cosine. This proves the maximum occurs at g = 1, also for zero and identical slopes.

For two histories the masks can differ from one another. They must stay fixed between each original reading and its reconstruction. If each endpoint error has norm at most ε then subtracting the two endpoints incurs error at most 2ε by the triangle inequality. The same argument gives 4ε for a difference of differences. This conclusion concerns the fixed material response. Coverage prediction errors, changes in registration and subsequent physical evolution are outside the argument.
