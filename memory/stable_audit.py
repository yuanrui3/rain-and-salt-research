"""Enumerate legal cuts on raw observations without merging intervals."""
from collections import Counter


def audit(nights):
    histories = [h for night in nights for h in night]
    values = sorted({x for h in histories for x in h})
    legal = [t for t in values[1:] if all((x<t)==(y<t) for x,y in histories)]
    counts = Counter(sum(x>=t for t in legal) for x,_ in histories)
    assert sorted(counts)==list(range(len(legal)+1))
    sizes = [counts[i] for i in range(len(counts))]
    direct,forced = set(),set()
    best = [0]*len(legal)
    for i,(a,b) in enumerate(nights):
        if not (all(x<y for x in a for y in b) or all(x>y for x in a for y in b)):
            direct.add(i)
        hits = [j for j,t in enumerate(legal) if (a[1]<t)!=(b[1]<t)]
        if not hits:
            forced.add(i)
        else:
            assert hits==list(range(hits[0],hits[-1]+1))
            # At each right edge retain the last possible start of a window.
            best[hits[-1]] = max(best[hits[-1]],hits[0]+1)
    dp = [0]
    for s in best:
        dp.append(max(dp[-1],1+dp[s-1]) if s else dp[-1])
    return sizes,direct,forced,dp[-1]


def lower_bound(rows,indices):
    # All exported values are binary64. Use the largest denominator as a
    # common power of two. Keep the signed four-way change intact.
    from fractions import Fraction
    den = max(x.as_integer_ratio()[1] for row in rows for h in row for x in h)
    def scale(x):
        p,q = x.as_integer_ratio()
        assert den%q==0
        return p*(den//q)
    total = 0
    for i in indices:
        (a,b),(c,d) = rows[i]
        total += abs(scale(d)+scale(a)-scale(b)-scale(c))
    return Fraction(total,2*den*len(rows))
