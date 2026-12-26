"""Independent exact check for one scalar table, two anchors and equal weights."""
from fractions import Fraction as F
from math import inf, lcm


def segments(points):
    """Trace the maximizer of height - t*cost by finding the next crossing."""
    height, cost = max(points, key=lambda p: (p[0], -p[1]))
    yield F(0), height, cost
    while cost:
        num, den = 0, 0
        for h,c in points:
            if c >= cost:
                continue
            a,b = height-h, cost-c
            # At a simultaneous crossing choose the smallest cost.
            if not den or a*den < num*b or (a*den == num*b and c < nxt[1]):
                num, den, nxt = a,b,(h,c)
        assert den > 0
        height, cost = nxt
        yield F(num,den), height, cost


def bounds(anchors, table):
    """Return sharp and separate squared factors as Fractions or infinities."""
    x = tuple(map(F,anchors))
    y = tuple(map(F,table))
    n = len(y)-1
    if len(x)!=2 or n<1 or not all(0<=a<=1 for a in x):
        raise ValueError('Two unit anchors and at least two codes required')
    dx = lcm(2*n, *(a.denominator for a in x))
    dy = lcm(*(b.denominator for b in y))
    step = dx//(2*n)
    heights = [int(b*dy) for b in y]
    events = []
    separate = 0
    for i,anchor in enumerate(x):
        pos = int(anchor*dx)
        k = (pos+step)//(2*step)
        points = []
        top, bottom = 0, 1
        for j,value in enumerate(heights):
            lo,hi = (2*j-1)*step, (2*j+1)*step
            cost = max(0,lo-pos,pos-hi)**2
            change = value-heights[k]
            if not cost and change:
                return inf, inf
            if change**2*bottom > top*cost:
                top,bottom = change**2,cost
            points.append((change,cost))
        separate += 8*F(top,bottom)
        for side in (0,1):
            signed = [((1-2*side)*v,c) for v,c in points]
            for t,h,c in segments(signed):
                events.append((t,2*i+side,h,c))
    events.sort()
    active = [(0,0)]*4
    best = F(0)
    for j,(t,cell,h,c) in enumerate(events):
        active[cell] = h,c
        if j+1 == len(events):
            assert all(pair == (0,0) for pair in active)
            break
        end = events[j+1][0]
        if end == t:
            continue
        z = sum(p[0] for p in active)
        cost = sum(p[1] for p in active)
        assert cost > 0
        # Maximize 4t(z-t*cost) on this closed interval.
        u = min(end,max(t,F(z,2*cost)))
        best = max(best,4*u*(z-u*cost))
    scale = F(dx,dy)**2
    return 4*best*scale, separate*scale
