# A single missing block suffices whenever any omission works

The [skip protocol](SkipPlan.md) permits arbitrarily many separated gaps. There is a shortcut for this particular question. If a strict advantage can be erased while keeping the original temperature-only limit, every minimum deletion witness has just one consecutive block.

Suppose the full temperature-only limit is B and the flagged limit is smaller. Then B is positive or infinite. Take any successful thinned log. Some retained pair i < j must realize B. The observations and their intervals did not change. This pair therefore realized B in the original unflagged data as well. Its two original flags were different, otherwise the original flagged limit would already have been B.

In the thinned log the pair has one common flag. It is binary, so exactly one of those two flags changed. Call its index h and its new predecessor p. Restore every deleted observation except those strictly between p and h.

* The flag at h still has predecessor p.
* If h is the earlier member, the later member has its original predecessor again. That predecessor can be h itself.
* If h is the later member, p cannot precede the earlier member. The earlier member has its original predecessor again.

Thus the pair still agrees. Its contribution is still B. Any deletions outside this one interval were unnecessary. The proof permits ties and multiple maximizing pairs. It does not apply to a target that falls when a difficult reading disappears, a flag with three or more values, or a state updated from several preceding observations.

## A checkable example

Let the consecutive temperatures be 1, 0, 0, 1, 1. The first visit supplies context. Give the four scored visits exact one-band readings 0, 0, 0, 1. The last two visits conflict at temperature 1, giving an infinite unflagged limit. Their flags differ. Removing either zero-temperature visit alone leaves a rise into the penultimate visit, and removing that penultimate visit destroys the only conflict. Removing both zero-temperature visits leaves a flat approach into both readings at temperature 1. The two-visit gap is minimal.

This [independent scan](skip_block.py) checks only this one-block family. The primary algorithm still searches all allowed predecessor pairs. Its shortest-path check and [exhaustive small cases](test_skip.py) include schedules with separated omissions. The shortcut is a mathematical consequence of the chosen objective, not evidence about how often observations go missing.
