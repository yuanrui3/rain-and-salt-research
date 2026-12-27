# Counting differences is cheaper than continuing every start

The [cut lists](QuietCuts.md) preserve the number of split readings for any two starting states. On the 12-bit grid they reduce 131,072 weather words to 5,542 classes. Requiring the correct final state for every possible start separates all 131,072 words again. A fixed-length index needs all 17 original bits. This concerns a shared block for arbitrary starts. A single known start can simply save its final state. A [weaker requirement](QuietFuture.md) preserves only future midpoint decisions.

On the three-bit grid only 21 final maps occur. Preserving both the map and the count function needs 362 classes, or nine index bits before dictionary cost. This grid also changes the response. Its smaller index does not establish equivalent fidelity.

## Evaluating the maps

The exact map has fixed slope and offset numerator Σ gⱼ 4ʲ 3¹⁶⁻ʲ for zero-based goal position j, over denominator 4¹⁷. Different words have different offsets. At their earliest differing position j, divide the numerator difference by 4ʲ. The first term is odd and every later term is divisible by four.

On either fixed grid, adjacent states remain ordered and at most one unit apart. Before rounding, adjacent outputs differ by at most three quarters, too little to skip an integer. Thus the minimum output and all inputs where the output rises encode the whole map. Apply each goal to the successive output levels and discard jumps whose two sides now round together. The 12-bit injectivity result comes from this finite enumeration.

## One more update can reveal a difference

Keep the original two extreme starts. Group words by their complete cut multiset. For each next goal we count words in groups where that next split indicator varies. This measures ambiguity, not misclassification. On the three-bit grid the high goal produces no ambiguity, while the low goal still does.

Each main row gives fractional bits (0 denotes exact), final maps, joint classes, words in groups with multiple maps, fixed index bits, then ambiguous words for low and high goals. Each following line gives the next goal and first pair of words sharing cuts but differing on that next indicator, or none.

```
0 131072 131072 129162 17 106252 106252
0 00000000000000000 00000000001011011
1 00000000000000000 00000000000000110
3 21 362 131066 9 40965 0
0 00000000000000001 00000000000000011
1 none
12 131072 131072 129288 17 107707 105656
0 00000000000000000 00000000100100111
1 00000000000000000 00000000000000110
```

Run `python -B inheritance/test_quiet_continue.py`. The [planned checks](QuietContinuePlan.md) compare every jump with a reverse lookup through independently rounded arrays. The test also reconstructs cut frequencies, class counts and first witness pairs separately. No claim is made about measured game saves or future visibility beyond the stated update.
