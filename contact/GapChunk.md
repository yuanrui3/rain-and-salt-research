# Joining independently checked segments

A [long conflict](GapWindow.md) can be invisible in every proper window. We can still check an entire path from summaries of its parts. Keep the minimum and maximum feasible first reading, last reading and last minus first reading. Mark an impossible segment as empty. **Six integer bounds suffice** for this bounded additive-error model.

## The shared reading

Let x be the first reading, y the shared reading and z the last. Let [p,q] be the overlap of the two segments’ allowed ranges for y. Let y−x lie in [e,f] and z−y in [g,h]. Given x and z, the possible shared readings are the intersection

    [p,q] ∩ [x+e,x+f] ∩ [z−h,z−g].

Reject a missing segment or empty overlap. Otherwise the intersection contains an integer exactly when each lower endpoint is at most each upper endpoint. In addition to the original outer ranges, this requires

    p−f ≤ x ≤ q−e
    p+g ≤ z ≤ q+h
    e+g ≤ z−x ≤ f+h.

For any selected y, the two interiors have independent witnesses because all constraints are on individual readings or consecutive changes. This assumes exactly one shared reading and consistent candidate histories. Longer overlaps may require more constraints.

## Tightening and composition

For outer intervals [a,b], [c,d] and difference interval [e,f], reject inverted ranges or disjoint [e,f] and [c−b,d−a]. Intersect the first interval with [c−f,d−e], the second with [a+e,b+f] and the difference with [c−b,d−a], using the input bounds. Each projection is exact because integer interval sums contain every intermediate integer. A one-reading segment has difference zero. One edge uses the [reading and step intersections](GapUnequal.md). Induction gives the representation at every length. Either parenthesization projects the same trajectory onto the same endpoints, so canonical composition is associative. The number of arithmetic operations per join is constant for fixed-width codes.

## Checks

At length four, 369,426 of 419,904 assignments admitted a common transcript. Both parenthesizations agreed with literal endpoint sets. Dropping the difference interval from each edge and retaining its two exact marginal ranges admitted **32 additional impossible assignments**. In the long-conflict examples the middle segment allows only (0,0) and (1,1). Replacing that relation by its rectangle let all 126 conflicts pass. At length three this control even forgets that the central singleton is one reading.

See the [plan](GapChunkPlan.md), [implementation and independent oracle](gap_chunk.py) and [counts](gap-chunk.txt). A [fixed-width index](GapPacking.md) stores these bounds. The summary preserves endpoint feasibility. It cannot by itself recover the interior transcript or count paths.
