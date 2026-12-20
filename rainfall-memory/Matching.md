# A second check on whether the two tolerances are attainable

Suppose the only three heights at one visit are 0, 1 and 50. At another visit they are 0, 50 and 51. Give every observation the same area ratio. Two short intervals cover all the heights. But if all three fixed predictions must be used on both visits, the middle prediction has to accommodate both 1 and 50. Its smallest possible worst error is 24.5. The example uses invented values.

The [unrestricted scalar check](Plan.md#calculation-and-independent-checks) is an unweighted instance of the [one-dimensional k-center problem](https://arxiv.org/abs/1301.7512), here with k = 3. Full coverage makes a different demand. Each visit must use every prediction and include every reported pair of values. We verify the original [assignment calculation](triplets.py) with an independent [geometric test](boxes.py). It uses exactly the same two quantities and tolerances.

## Testing fixed tolerances

1. Draw a rectangle around a proposed prediction. Its horizontal half-width is the height tolerance and its vertical half-width is the area-ratio tolerance. A measurement assigned to that prediction must lie inside the rectangle.
2. Move the left and bottom edges to the smallest assigned value of each coordinate. This preserves all assigned measurements. It suffices to try lower corners formed by any observed height and any observed area ratio. They can come from different observations. A rectangle that covers a subset of another's observations can be discarded because predictions may repeat.
3. Keep rectangles reaching every visit. Choose three, allowing repeats. At a given visit, each distinct observation must be assigned at least one of the three rectangles. For every subset of observations, count the rectangles that reach at least one member. If that count is always at least the size of the subset, [Hall's theorem](https://doi.org/10.1112/jlms/s1-10.37.26) guarantees distinct representatives. Any remaining rectangle may take a measurement it reaches at this visit. Check all five visits with the same three rectangles.

## Checking optimality

For a proposed optimum, require feasibility at its reported radii. To test whether the first coordinate can improve, ignore the second by allowing its entire observed range. Require the first diameter to be strictly smaller than twice its reported radius. To test whether the second can improve while retaining the first, allow the first bound inclusively and impose a strict second bound. Both improvement tests must fail. An anchored interval includes its lower endpoint and excludes its upper endpoint in a strict test. This checks whether the span is strictly smaller than the bound. It never adjusts a tolerance by a floating-point increment.

Repeat with area ratio as the first priority. The [regression tests](test_boxes.py) compare both orders with the assignment calculation on 196 cases, exercise the obstruction above and reject three deliberately incorrect optima. This check adds no new outcome or measurement.
