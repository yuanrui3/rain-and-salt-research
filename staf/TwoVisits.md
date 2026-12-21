# Can two visits distinguish a normal change from lamp gain?

**Six lights can illuminate both surfaces, span three dimensions and still leave the angle of a normal change ambiguous.** The diagnostic below concerns one registered site at two visits, with a fixed but unknown gain for each lamp. It uses invented inputs. It makes no claim about the calibration, reflectance or observations of the [rock sequence](README.md).

## What is observed?

Let pᵢ point toward lamp i. Write a and b for the two unit normals multiplied by their respective positive diffuse scales. All dot products below are strictly positive. The two scalar measurements are

    rᵢ = gᵢ pᵢ·a,       sᵢ = gᵢ pᵢ·b.

The gain gᵢ > 0 is constant across the two visits but can differ between lamps. We can absorb a fixed ray normalization into it. The model assumes linear measurements, no ambient offset, no specular term and a fixed direction per lamp. We must already know the correspondence. A change in albedo is allowed.

For candidate vectors u,w each lamp supplies a row of a homogeneous system M with six columns,

    sᵢ pᵢ·u − rᵢ pᵢ·w = 0.

If M has rank five, both vectors are determined up to common scale. Positivity selects the sign. Normalize each to recover both normal directions. No absolute albedo is identified. If the rank is lower, a small perturbation along an independent null vector keeps all dot products positive. Setting the new gain to rᵢ/(pᵢ·u) then matches both readings. For nonparallel a,b this changes at least one direction, since scaling the two original vectors separately would require equal scalings. This argument does not require every ambiguity to change the angle between the normals.

## Relation to existing work

[Cho et al.](https://doi.org/10.1109/TPAMI.2018.2873295) study photometric stereo with known illumination directions and unknown light strengths or exposures. Here two registered visits play the role of two diffuse vectors. With P the matrix of lamp rows, the observation matrix is diag(g) P [a b]. This is also a subspace model for blind gain calibration. In [Li, Lee and Bresler, Theorem 2.1](https://arxiv.org/pdf/1512.07293#page=7), the generic complex identifiability bound for two signals in dimension three requires at least five rows, since (n−1)/(n−3) ≤ 2 exactly when n ≥ 5 for n > 3. The theorem concerns almost all configurations and leaves particular rigs open. With four lamps M has only four rows, so it cannot reach rank five under the present assumptions.

Our purpose is to diagnose a specific pair in real, strictly lit geometry. We make no priority claim for gain elimination, the generic sample count or the conic criterion.

## A geometric criterion

Lift a direction p = (x,y,z) to V(p) = (x²,y²,z²,xy,xz,yz). For independent a,b, let v = a × b. Then

    rank M = rank of the rows V(p₁), …, V(pₘ), V(v) minus one.

To prove this, map (u,w) to the quadratic

    Q(p) = (p·b)(p·u) − (p·a)(p·w).

Its kernel is the common scaling line. Indeed, if Q vanishes everywhere, on the plane perpendicular to a the form p·u vanishes except possibly along the line perpendicular to both a and b. By continuity it vanishes on the whole plane, so u is a multiple of a. Substitution gives the same multiple of b for w. The image therefore has dimension five. Every image quadratic vanishes at v. Since v is nonzero, vanishing there is one independent linear constraint on the six coefficients. This identifies the entire image. Evaluating the quadratic at the lamps after imposing that constraint gives the stated rank, since the common row multipliers gᵢ are nonzero.

Equivalently, ambiguity occurs exactly when a nonzero homogeneous quadratic vanishes on all the light directions and on v. Six independent lifted rows suffice for every nonparallel pair. With five independent lifted rows, the single conic they define can pass through v for one pair and miss it for another. This explains why the answer can depend on the material state even when all lamps remain active.

## Same readings, different angles

Use the six directions (−3,±4,5), (−4,±3,5) and (−5,±12,13). They all satisfy x² + y² = z². Consider the following alternatives.

| Visit | First explanation | Second explanation |
|---|---|---|
| Earlier | a = (−2,0,2) | u = (−2,2,2) |
| Later | b = (−2,1,2) | w = (−1,3,3) |

All four vectors face every lamp. Direct multiplication gives Q(p) = 2(x² + y² − z²). The first explanation with unit gains and the second with gains (pᵢ·a)/(pᵢ·u) give exactly the same twelve readings. Yet the squared cosine between the visit normals changes from 8/9 to 49/57. The two angles are acute and distinct.

Each set of five lamps has ordinary rank three and lifted rank five. M has rank four for the ambiguous pair. Changing the true pair to (0,0,1) and (0,1,2) gives rank five on every fold. Keeping the original pair and adding the axial lamp (0,0,1) to any five also gives rank five. Adding a seventh lamp on the same conic cannot remove the quadratic ambiguity where both explanations remain positive.

![Six lamp rays and the cross products of both pairs lie on a circle in the z=1 chart. Their two normal changes are 19.47° and 22.00°.](visits.svg)

The plot divides each vector by its last coordinate, including the cross products. It shows directions as projective points. The circle comes from setting z = 1 in the homogeneous quadratic. Positivity of the lamp readings was checked on the original directed rays.

## An extra lamp can restore rank without resolving the angle in noise

Add p = (−3,4,5+δ), with δ > 0. The original six rows span five quadratic coordinates. The new ray leaves their conic, so the lifted rows now span six. The exact pair is identifiable. Match the earlier reading by adjusting the alternative gain as before. Only the new lamp’s later reading differs. Relative to the first explanation its absolute discrepancy is

    |Q(p)| / [(p·u)(p·b)] = (20δ + 2δ²) / [(24 + 2δ)(20 + 2δ)].

At δ = 1/1000 this is below 0.000042. The angles are unchanged. For any positive tolerance on that reading we can choose δ small enough that both explanations fit the first explanation’s data within tolerance despite exact rank five. The chosen displacement and tolerance are illustrative. No sensor precision is assumed.

## Limits for a measurement study

If a and b are parallel, the cross product is zero and the lifted criterion above does not apply. Under full ordinary lamp span, a constant positive ratio sᵢ/rᵢ forces b to be that multiple of a. One can identify zero directional change while the common direction remains uncertain.

Even exact rank five need not imply a useful estimate in noise. Check conditioning with a stated measurement error model. Changing lamp gains independently between visits destroys the cancellation. Known gains, multiple sites with shared gains or measured albedos add constraints. The calculation establishes neither an estimator for roughness nor evidence of weathering from a change in pixel intensity.

Run `python staf/test_two_visits.py` from the repository root for exact row reduction by two methods, all six leave-one-out checks, equality of the observations and the distinct angles. Reproduce the diagram with `python staf/visit_figure.py`. The [single-visit active-light check](active.py) addresses a separate loss of information due to clipping.

[Adding a third visit](ThreeVisits.md) gives a separate test of how the choice of states affects calibration.
