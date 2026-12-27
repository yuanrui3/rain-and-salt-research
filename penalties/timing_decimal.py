"""Recompute all membership flags from separate high-precision residuals."""
from decimal import Decimal as D, localcontext
from itertools import product

TOL = D(1e-9)


def ice(cell):
    return [[max(D(0),-D(float(cell[0])))]]


def material(cells,indices):
    return [[D(float(cell[i])) for i in indices] for cell in cells]


def contrasts(rows):
    return [[[x-y for x,y in zip(a,b,strict=True)]
             for a,b in zip(rows[i],rows[i+1],strict=True)] for i in (0,2)]


def squared(a,b):
    return sum((x-y)**2 for x,y in zip(a,b,strict=True))


def evaluate(rows,truth):
    a,b = contrasts(rows)
    t,u = contrasts(truth)
    assert t==u
    drift = (sum(squared(x,y) for x,y in zip(a,b,strict=True))/len(a)).sqrt()
    err = [sum(squared(x,y).sqrt() for x,y in zip(s,t,strict=True))/len(a) for s in (a,b)]
    return drift,*err


def envelope(lines):
    # The pointwise minimum of lines is linear between their crossings.
    # Constant drift constraints only gate feasibility.
    if any(d<=TOL for d,a,b in lines):
        return False,False,False
    def margin(p):
        return min(b+p*(a-b) for _,a,b in lines)
    first,last = margin(D(0)),margin(D(1))
    best = max(first,last)
    for (_,a,b),(_,x,y) in product(lines,repeat=2):
        slope = (a-b)-(x-y)
        if slope:
            p = (y-b)/slope
            if 0<p<1:
                best = max(best,margin(p))
    return min(first,last)>TOL, best>TOL, best>TOL>=max(first,last)


def independent(capture):
    ref,_,target,cases = capture
    with localcontext() as context:
        context.prec = 60
        for j in range(164):
            all_lines = []
            flags = []
            for key in product(('neural','analytic'),('reference','predicted')):
                arms = []
                for arm in ('main','both'):
                    q,_,_,views = cases[arm]
                    images = views[key][0][j]
                    scores = [evaluate(list(map(ice,q[j])),list(map(ice,ref[j])))]
                    for indices in ([3],[0,1,2]):
                        scores.append(evaluate([material(cell,indices) for cell in images],
                                               [material(cell,indices) for cell in target[j]]))
                    arms.append(scores)
                lines = [[sign*(b-a) for a,b in zip(x,y,strict=True)]
                         for sign,x,y in zip((-1,1,1),*arms,strict=True)]
                flags.append(envelope(lines))
                all_lines.extend(lines)
            every,some,only = zip(*flags,strict=True)
            robust,feasible,_ = envelope(all_lines)
            assert robust==all(every)
            yield robust,all(only),any(only),feasible,all(some),any(some)
