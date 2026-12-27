# Even site-by-site agreement can hide a lighting change

The [first exchange](Oblique.md) changed local scores. In a [second synthetic control](MirrorPlan.md), both early pairs lie in the xz plane and have opposite ordering. The two late pairs are mirror images across that plane. Swapping them reflects each site's entire four-normal record, leaving the early normals fixed. Reflection preserves lengths and dot products and commutes with the shortest-arc transport formula. All five distances therefore agree at every key, even though the two keys have different scores.

Under a directional light with y component 5/13 and z component 12/13, the two late normals differ in y by √3/2 at the first site. Reflection reverses that component. All dot products remain positive. The first site's signed cosine contrast changes by −5√3/13 (about −0.666), the second by the opposite amount. An overhead lamp sees no change. Averaging signed changes over the sites or over the two mirrored oblique lamps hides the effect.

The [test](test_mirror.py) confirms both transport implementations and checks the responses separately. Retain directional responses by site and lamp before pooling. One informative direction detects this particular exchange. It cannot certify provenance or general registration. This calculation uses ideal diffuse shading without shadows or camera effects.
