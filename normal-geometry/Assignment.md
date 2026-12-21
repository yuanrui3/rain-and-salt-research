# The same light directions can give opposite rankings

Take the four sites in the [shared-sky example](Sky.md). Three receive the light X = (1,0,1)/√2 and one receives Y = (0,1,1)/√2. Which site receives Y is the only change. The normals, intensity, elevation, distribution of light directions across sites and irradiance on flat ground stay fixed.

| Site receiving Y | Sum of B's squared drift minus A's |
|---|---:|
| 1 | 4/5 |
| 2 | −912/4225 |
| 3 | 5172/4225 |
| 4 | 426/845 |

Changing the assignment can reverse the ranking even with an identical histogram of directions. The mean across the four assignments need not represent any one of them.

## A sharp bound for two directions

Let Xᵢ and Yᵢ be the local signed gaps at registered site i when illuminated by X and Y respectively. Keep the choice fixed across all histories, schedules and predictors at that site. If there are repeated storms, average within the site first. For fixed positive site weights include the weights in both gaps.

For exactly k sites receiving Y, start with the sum of Xᵢ. Add the k smallest values of Yᵢ − Xᵢ for the minimum or the k largest for the maximum. Exchanging a selected larger increment for a smaller unselected one cannot raise the total. Repeating gives the minimum. Reverse the ordering for the maximum. Both bounds are attained, including with ties.

This only takes a sort after the two local evaluations. The bound assumes arbitrary assignments at the specified count. It does not impose a contiguous canopy, infer real illumination, or allow the direction to vary between the cells of a contrast. Applying it to a real scene would require registering illumination to the same sites as the material.

The [exact test](test_assignment.py) checks every allocation of the two lights at the four sites. It also checks all counts on generated arrays with tied and negative increments.
