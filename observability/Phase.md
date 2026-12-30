# Why two samples can miss a patch more often than expected

Consider a surface change seen from directly above. We want to know whether any point sample falls inside. This question differs from integrating the covered area of a pixel. We assume opaque geometry, a fixed orthographic view and a single translation shared by every sample on a square lattice.

Consider one triangular patch with horizontal coordinates in millimetres (−32,0), (32,0), (20,120). The ground height is −.8|x+y|. The triangle's three heights exceed the ground there by 23, 13 and 42 mm. The interior height interpolates these three heights linearly. The triangle is below ground precisely where its height lies below **both** planes .8(x+y) and −.8(x+y). Intersecting these two half-planes with the projected triangle gives a footprint of 893.92 mm² out of 3,840 mm². All three vertices and the centroid are above ground.

For a uniform translation over a 40 mm square the expected number of samples in the footprint is 893.92/1,600, about .559. This is not the chance of hitting it. Some phases put two points inside. The miss probability is 7,644,003/16,892,000, about .4525.

| Second lattice relative to the first | Chance both miss |
|---|---:|
| Same sample positions | .452522 |
| Independent uniform phase | .204776 |
| 20 mm horizontal shift | .108216 |
| 20 mm vertical shift | .251615 |
| 20 mm shift on both axes | .068634 |

For a fixed shift, both lattices share one random phase. The horizontal offset did better than independent samples here, while the vertical offset did worse. Rotating the triangle and ridge together could interchange those results. An ordering on this footprint is insufficient to select a general sampling pattern.

[For the exact calculation](test_phase.py), translate a copy of the footprint into phase coordinates for each possible lattice point, then clip to the phase square. A phase covered by N polygons gives N hits. The sum of k-way intersection areas divided by the square area is the expected value of the binomial coefficient C(N,k). Inclusion and exclusion gives the probability of at least one hit. A second calculation integrates the area at each multiplicity by sweeping vertical strips between edge crossings.

The calculation describes idealized sample locations. It cannot predict contrast, temporal reconstruction, visibility through foliage or the appearance of a rendered scene.
