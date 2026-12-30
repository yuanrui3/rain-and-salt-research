# Can a second light distinguish the two explanations?

In the [scalar example](README.md) a changing surface and a fixed surface under local lighting produce identical readings. Consider adding a known amount of light to the changing surface. What if the amount reaching the fixed surface is uncertain and varies smoothly across the patch? Here we allow an arbitrary affine spatial gradient at each time.

Use the same 8 by 8 patch. Let i = 8y+x with x and y from 0 to 7. At rank r, set q = r(r+1)/16384, A = 1/2 for i below 4 and 1/4 elsewhere, B = (1+x)/32. The original reading is I = A+Bq. The two explanations are response I under unit light and response A under light I/A.

Hold time, pose, state and ambient light fixed between two measurements. Add h = 1/4 to the illumination in the first explanation and h g(x,y) in the second. Normalize the increase in intensity by h A using the known initial A. The predictions become I/A and g. The reference panel places no constraint on g here.

**The smallest possible maximum absolute difference for affine g is 31q/256.** Excluding just the first four cells reduces this to zero. The remaining 60 cells all have I/A = 1+q(x+1)/8, an affine function. If every cell can have its own gain, g = I/A fits the entire patch exactly.

## Four readings suffice for a lower bound

Use weights −31, 25, 7, −1 at (3,0), (4,0), (0,1), (7,7), respectively. Their sum and weighted x and y coordinates vanish. The weighted sum of any affine gain is therefore zero. Relative to the ordinary-cell affine formula, only (3,0) differs among the four, by −q/4. The weighted residual is 31q/4. Dividing by the absolute weight sum of 64 gives the lower bound.

The following gain attains that error over all 64 cells.

    g(x,y) = 1 + (q/16) [2(x+1) + (−39+2x+8y)/16]

For the first four cells the residual in units of q/256 is 23−18x. Elsewhere it is 39−2x−8y. Both stay in [−31,31]. A simpler three-point check on column 3 using weights −6,7,−1 at rows 0,1,7 gives a weaker bound of 3q/28.

The [exact check](test_probe.py) compares ranks 0, 40, 59 and 99 with the original arrays and checks positive, unclipped responses. At rank zero both models still coincide. A stable panel alone cannot provide the controlled second reading. The result concerns a stipulated linear response and known normalization. Changing shadows, camera processing, pose drift or an unconstrained light field could invalidate the comparison. It does not identify a normal or roughness from a photograph.
