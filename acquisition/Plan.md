# Three orders in a time-skip comparison

## Question and scope fixed before running

Can a sequential measurement conceal or exaggerate a real schedule effect on the signed response to weather order? Cross weather order, physical update schedule and acquisition order at the same sites. Include simultaneous measurements. Use only constructed weather and a training phase of the existing synthetic material. No refitting, inspected storm cohorts, reserved groups, engine frames, actual photographs or model selection.

## Physical specification

Use the [pond equation](../transition/cell.py). Start at heat −12 and rime 0.25. Offshore fraction and fetch are one. Water temperature, wind, rain, cloud and added frost are zero. Specify (air °C, sun proxy, relative humidity percent) as follows.

* A is (−6, 0, 90) for one hour.
* B is (2, 0.5, 30) for one hour.
* C is (1, 0.25, 40) for 40 minutes.
* Continue C during the measurement, with the target 120 seconds after the common 40 minutes.

Integrate A then B and B then A continuously. For the next 40 minutes use one discrete step, four equal discrete steps or the continuous solution. For the last 120 seconds and the measurement offsets use continuous evolution from a saved copy of the 40-minute endpoint. Reads never advance the stored state. Check ice thickness stays above 1.6 mm throughout. This isolates rime under saturated thickness. Report signed A-first minus B-first rime at the target and four-step minus one-step drift. Use a continuous split control.

## Registered material and acquisition

Use frost = 0.85 times rime, with no quantization and full coverage. Use [analytic and frozen neural material](../materials/ice.py) at phase zero on a 4 × 4 uniform grid of cell centres. No moving geometry. Report RMS schedule drift of the signed roughness and normal responses at target time. For normals use vector lengths. The two modes test sensitivity to the material function and are never ranked for realism.

Use view (0,0,1) and lights (3,0,4), (−3,0,4), (0,3,4), (0,−3,4) divided by five. As in the [lighting study](../sensitivity/transfer.py), response is the positive incident cosine times 0.3 plus half the positive half-vector cosine to the power 2/roughness²−2, with both terms inside the incident multiplier. Read all lights at the target or expose them in forward or reverse order with offsets −105, −35, 35, 105 seconds. Use the same offset for both histories within each light. Restore light index order before subtraction.

## Fixed reporting and checks

Let D(s,m) be the image response A-first minus B-first under schedule s and measurement m. For every mode report the following RMS values over 64 site and light entries, with signed differences taken first.

1. Simultaneous four-minus-one drift G and its difference from the drift seen when both schedules use forward order or both use reverse order. Also report RMS error of each simultaneous schedule response relative to continuous.
2. With physical schedule held at continuous, reverse minus forward response. This isolates an apparent drift that acquisition alone could introduce.
3. Compare four reverse minus one forward and four forward minus one reverse. Report apparent drift, error relative to G, sign disagreements with G and ties on either side at absolute tolerance 1e−10. Include the average of the two crossed contrasts. Compare its error to each separate error without assuming which will win.

Independently check every physical state with scalar ice-only integration, shading by components and log powers, and crossed decomposition by direct signed sums versus a factor contrast. Check null histories, read order independence, reset to simultaneous timing, and split continuous evolution. Require agreement to 1e−10 absolute or withhold interpretation. Report all zero and adverse outcomes. This single controlled pair measures a possible confound. The 64 entries are dependent and cannot estimate a population effect.
