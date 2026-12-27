# An exact window update for prescribed loading and recovery

In the [positive pressure example](PressureBounds.md), a sum sufficed because the surface never recovered. Consider a separate integer model for a site with state x between 0 and N. Each tick adds a prescribed signed integer d, then clips to [0,N]. Positive steps deepen the indentation and negative steps reduce it. The sequence (+3, −3) ends at zero when N = 3. Reversing the order ends at three despite the same sum. This model is an invented control for ordered updates.

## Retaining a window for an unknown starting state

A whole window acts as a function of its starting state. Store three integers s, l and w giving

    f(x) = l + min(w, max(0, x − s)).

The output starts at l, rises one unit per step for w steps starting at input s, then stays at l + w. Require s,l ≥ 0 and max(s,l) + w ≤ N with w ≥ 0. For a constant function use s = 0. The empty window gives (0,0,N). A single step has width max(0,N − |d|), low value d clipped to [0,N], and start max(0,−d) for positive width.

To append a second function g after f, the output endpoints become g(l) and g(l + w). Their difference gives the new width. If positive, the rising portion starts at s + max(0, s_g − l). Indeed f must reach the start of the rising portion of g before their composition can rise, and neither can resume rising after reaching its upper plateau. For zero width use the constant convention. This proves closure. The representation is unique because the endpoints give the range and the first unit increase fixes the start. Grouping consecutive windows therefore cannot change the record.

## How many bits are necessary?

There are N + 1 constant functions. For each positive width w there are (N − w + 1)² independent choices of start and low value. Every such function is attainable. Apply changes −s, N − w, −(N − w), l in order. The middle two steps impose the upper limit w and the final step never exceeds N. These changes can be split into unit steps of the same sign. A step of −N followed by l reaches a constant.

The exact number of functions is N + 1 + N(N + 1)(2N + 1)/6. A deterministic archive that must give the right final state for **every** starting state needs a distinct label for each function. For N = 255 there are 5,559,936 functions, so a single fixed-width label needs 23 bits. The [encoder](recovery_window.py) lists constants first, then widths from largest to smallest, then start and low value in row order. A byte-aligned implementation would use three bytes unless it packs across records.

This is a bound for an arbitrary-length window with known cap and no other information at decoding. If the only query is the final state for an already known initial state, one byte suffices at N = 255. The update preserves neither event timing nor intermediate values. A [short window with a unit step limit](Budget.md) can require fewer bits. A simulation whose contact forces depend on the evolving surface cannot generally reuse one prescribed sequence for a different starting state.

Run `python contact/test_recovery_window.py`. For caps 0 through 10 the test independently generates every reachable function by applying unit steps to explicit tables. It checks the count, composition of every ordered pair, and label round trips. For cap 255 it checks the count and the corners of every width block.

## Related mathematics

The shape of these maps has a precedent. [Umar and Zubairu (2021), Lemma 12, pp. 313–314](https://doi.org/10.12958/adm1816), characterize regular full contractions that preserve or reverse order on a finite chain. For the nonconstant order-preserving case, set their chain length n = N + 1, image size p = w + 1, first block parameter a = s and image offset x = l. Subtracting one from the input and output indices gives exactly the two plateaus and unit-slope middle above. Their Theorem 6 gives closure for the broader class. We use the order-preserving form and ask [which distinctions a signed response needs](ContrastWindow.md). We make no priority claim for the function family.

A [staircase transfer](WashTransfer.md) extends the model to floor halving. The [replay protocol](WashTransferPlan.md) tests it against the stamped film.
