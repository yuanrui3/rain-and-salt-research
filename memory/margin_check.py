"""Direct checks on allowed cuts between original, unmerged readings."""
from fractions import Fraction as F


def choices(nights,gap,strict):
    x = sorted(set(v for pair in nights for h in pair for v in h))
    rank = {v:j for j,v in enumerate(x)}
    allowed = []
    for j in range(1,len(x)):
        size = F(x[j])-F(x[j-1])
        if size>gap or (size==gap and not strict):
            allowed.append(j)
    required = [sorted((rank[a],rank[b])) for h,k in nights for a,b in zip(h,k,strict=True)]
    histories = [sorted(rank[x] for x in h) for pair in nights for h in pair]
    return allowed,required,histories


def minimum_cuts(nights,gap,strict):
    cuts,pairs,_ = choices(nights,gap,strict)
    selected = []
    for lo,hi in sorted(pairs,key=lambda p:p[1]):
        if selected and lo<selected[-1]:
            continue
        pick = next((x for x in reversed(cuts) if lo<x<=hi),None)
        if pick is None:
            return None
        selected.append(pick)
    return len(selected)


def audit(nights,gap,strict,cap):
    cuts,pairs,histories = choices(nights,gap,strict)
    # At each cut store the history IDs whose order-preserving labels
    # differ between numerical steps because they straddle this cut.
    spans = {0:0}
    for j in cuts:
        spans[j] = sum(1<<i for i,(a,b) in enumerate(histories) if a<j<=b)
    labels = {0:[0]+[None]*cap}
    best = None
    for pos,i in enumerate([0]+cuts):
        if i not in labels:
            continue
        deadline = min((b for a,b in pairs if a>=i),default=None)
        if deadline is None:
            for k,value in enumerate(labels[i]):
                if value is not None and (best is None or (value,k)<best):
                    best = value,k
            continue
        # Any already counted history crossing j must also cross i.
        for j in cuts[pos:]:
            if j>deadline:
                break
            extra = (spans[j] & ~spans[i]).bit_count()
            if j not in labels:
                labels[j] = [None]*(cap+1)
            for k,cost in enumerate(labels[i][:-1],1):
                if cost is not None and (labels[j][k] is None or cost+extra<labels[j][k]):
                    labels[j][k] = cost+extra
    return best


def verify(nights,cap,limit,answer):
    gap,nominal,boundary = answer
    for strict,result in ((False,nominal),(True,boundary)):
        actual = audit(nights,gap,strict,cap)
        if result is None:
            assert actual is None
        else:
            assert actual==(result[0],len(result[1]))
        if limit==2*len(nights):
            n = minimum_cuts(nights,gap,strict)
            assert (n is None or n>cap)==strict
