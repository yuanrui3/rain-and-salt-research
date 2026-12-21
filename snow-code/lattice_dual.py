"""Independent fixed-baseline check by decreasing gains and raising a common curve."""
from bisect import bisect_left,bisect_right
from fractions import Fraction as F


def reverse(rows,t,base,grid,limit):
    """Bound every possible gain from above. Do not use the forward solver."""
    gains = [grid[-1]]*len(rows)
    for step in range(1,limit+1):
        low = [F(0)]
        for j in range(1,len(rows[0])-1):
            q = low[-1]
            for row,b,g in zip(rows,base,gains):
                short = (1-t)*row[j]-b
                if short>0:
                    if not g or short>g:
                        return 'no',step
                    q = max(q,grid[bisect_left(grid,short/g)])
            low.append(q)
        low.append(F(1))
        updated = []
        for r,b,g in zip(rows,base,gains):
            top = g
            for q,y in zip(low,r):
                available = (1+t)*y-b
                if available<0 or b+g*q<(1-t)*y:
                    return 'no',step
                if q:
                    top = min(top,grid[bisect_right(grid,available/q)-1])
            updated.append(top)
        if updated==gains:
            return 'yes',step
        gains = updated
    return 'unknown',limit


def verify_search(rows,t,first,grid,limit=100000):
    """Check the same search using filtered grid lists and descending gains."""
    from itertools import product
    first = tuple(first)
    answer,steps = reverse(rows,t,first,grid,limit)
    if answer!='no':
        return answer,answer,1,steps
    choices = []
    for r in rows:
        bottom = r[0]*(1-t)
        top = min(r)*(1+t)
        choices.append([b for b in grid if bottom<=b<=top])
    n = 1
    for b in product(*choices):
        if b==first:
            continue
        if steps>=limit:
            return answer,'unknown',n,steps
        decision,effort = reverse(rows,t,b,grid,limit-steps)
        n += 1
        steps += effort
        if decision!='no':
            return answer,decision,n,steps
    return answer,'no',n,steps
