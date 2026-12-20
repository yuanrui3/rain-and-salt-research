# Can the next scan change what we thought was ice?

A sequence can be well registered and still be unsuitable for forecasting from its early frames. The distinction matters when the initial mask is an input to the predictor and its boundary also sets the shading normal.

## What the instruments can establish

[Dick et al. (2026), §§3.2.1–3.2.2](https://doi.org/10.5194/essd-18-2875-2026) followed dry snow in 20 experiments. A scan cycle began every four hours. The high-resolution acquisition alone took about 48 minutes, one fifth of that interval. To register these volumes the authors used a later, lower-resolution scan of the sample and its holder. They then classified ice and air jointly across the time series with a penalty on the four-dimensional interface. The [archive description](https://doi.org/10.1594/PANGAEA.992556) identifies binary volumes and videos.

These measurements can describe the evolution of reconstructed internal ice geometry. A timestamp on one binary volume does not establish that the volume could have been produced by that time. First account for the registration scan. Then check whether later observations affect earlier labels. Splitting by specimen prevents overlap between training and test specimens but leaves both of these issues within a specimen. The acquisition duration alone does not imply uniform temporal averaging.

[Lombardo et al. (2025), §§2.6–2.7 and data availability](https://doi.org/10.5194/tc-19-4437-2025) offer a complementary wet-snow measurement. They recorded neutron radiographs at intervals of 10–15 seconds. Their flow estimate uses the **change** between water profiles and they describe smoothing the results for display. Account for both images before treating a rate as available. Recompute from past measurements or establish the exact filter support before treating a plotted value as an input. The reported window length alone does not specify its alignment. Their availability statement separates inverse-fitting data and videos from material available on request.

Neither protocol supplies the paired interventions, optical roughness and registered shading normals needed to assess a predicted action effect on appearance. The papers and catalogue descriptions motivate the following check. No experimental volumes, videos or measured trajectories enter it.

## A test for one class of smoothing methods

Give each earlier site a binary value xᵢ, with 1 for ice. Clamp its later neighbours to b. Minimize

    E(x,b) = Σᵢ cᵢ xᵢ + Σᵢⱼ wᵢⱼ |xᵢ − xⱼ| + Σᵢₖ vᵢₖ |xᵢ − bₖ|.

Costs c may have either sign. All disagreement weights must be nonnegative. Hold the earlier evidence, registration, graph and weights fixed. Allow every binary boundary, including the two uniform ones. This is a simplified cut model. We have not reconstructed the tomography algorithm.

With one site, c = 1 and v = 2, a later 0 makes the earlier optimum 0. A later 1 makes it 1. The earlier measurement did not change. With v = 1 the latter case instead ties. A deterministic tie rule can hide this ambiguity.

**Two boundary solves suffice.** Let L be the componentwise smallest optimizer with every later neighbour set to 0 and H the componentwise largest with every later neighbour set to 1. For any boundary and any optimizer x,

    L ≤ x ≤ H.

To verify this, order two boundaries b ≤ d and take respective minimizers u and v. Assigning the smaller label to each site of the first solution and the larger to the second preserves the sum of the single-site costs. Sorting the two labels at each end of an edge cannot increase the sum of the two absolute differences. This also holds across the boundary since b and d are already ordered. Thus the componentwise minimum and maximum must still minimize their respective energies. With equal boundaries this proves the existence of the least and greatest solutions by repeated sorting. Comparing first with the least solution for boundary 0 and then with the greatest for boundary 1 gives the bounds.

At a site, Lᵢ = Hᵢ certifies agreement across **all** optimal labels and boundaries. If they differ, both labels occur among allowed optimizers, possibly through ties. For a constrained set of physically attainable boundaries, agreement still suffices but disagreement can be inconclusive. This is an application of established reasoning about binary energies and boundary conditions. See [Swoboda et al., §2](https://hci.iwr.uni-heidelberg.de/vislearn/HTML/people/bogdan/publications/papers/swoboda-PersistencyPotts-ssvm2013.pdf#page=3) for related work on partial optimality.

## Independent enumeration

Run `python availability/smoothing.py` from the repository root. The [check](smoothing.py) uses two sites at each of two earlier times, joined by spatial edges of weight 1 and temporal edges of weight 2. The next time supplies two boundary bits. The four costs range independently over −1, 0 and 1 and each crossing weight over 0, 1 and 2. The two extreme solves use lexicographic first and last minima, which coincide with the componentwise extremes by the sorting argument. An independent bit-mask enumeration scores all 16 earlier fields at each of the four possible boundaries, retaining ties.

| Result at one site | Site checks |
|---|---:|
| All boundaries and optimizers agree | 624 |
| Two boundaries force opposite labels at that site | 1,616 |
| Both labels occur but opposite labels are never both forced by different boundaries | 676 |

The 2,916 checks reuse four sites in each of 729 invented configurations. They are neither independent trials nor estimates of how often measured snow changes classification. With one site of cost 1 and crossing weights +2 and −2, both uniform boundaries force 0 but the mixed boundary (1,0) forces 1. The implementation rejects negative weights.

## Consequence for a forecast

For a monotone output such as ice volume, evaluating it on L and H gives exact extrema over the stated optimizer set. A normal estimated from spatial differences is not monotone. For a fixed local estimator, agreement on **every** voxel it reads suffices to freeze the output. Two equal normal estimates at the extreme masks alone do not suffice. Recheck registration and all fitted preprocessing separately.

For example, give two neighbouring height bits zero data cost, one spatial edge of weight 1 and a weight of 2 to each site's own later bit. Copying the boundary costs at most 1, while deviating costs at least 2. The four boundaries therefore produce unique slopes 0, +1, −1 and 0 in lexicographic order, with unit spacing and height. The uniform boundaries give identical vertical normals. The mixed boundaries tilt them by 45° in opposite directions. This two-column height example tests a stencil, with no optical claim about snow.

For a future measured comparison, hold out whole specimens. Build inputs from data delivered by the forecast time, then replace the later scans and verify that every input, transform and eligibility mask stays fixed. Compare forecasts against a common, separately documented reconstruction. If only a full-sequence segmentation exists, restrict the claim to retrospective geometry. See the [input audit](README.md) and [recording-duration control](Duration.md).
