"""Exact discrete feasibility of a nonnegative monotone curve and row gains."""
from bisect import bisect_left,bisect_right
from fractions import Fraction as F
from itertools import product
from struct import unpack


def half_grid():
    return tuple(F(unpack('<e',i.to_bytes(2,'little'))[0]) for i in range(31*1024))


def fixed(bounds,base,grid,budget):
    """Return decision, table if found, and number of steps."""
    width = len(bounds[0])
    gains = (F(0),)*len(base)
    for step in range(1,budget+1):
        curve = [F(0)]+[F(1)]*(width-1)
        for b,g,row in zip(base,gains,bounds):
            if any(b>u for _,u in row) or b+g>row[-1][1]:
                return 'no',None,step
            if g:
                for j in range(1,width-1):
                    top = (row[j][1]-b)/g
                    if top<curve[j]:
                        curve[j] = grid[bisect_right(grid,top)-1]
        for j in range(width-2,0,-1):
            curve[j] = min(curve[j],curve[j+1])
        new = []
        for b,g,row in zip(base,gains,bounds):
            need = g
            for q,(lower,_) in zip(curve,row):
                if lower>b:
                    if not q:
                        return 'no',None,step
                    need = max(need,(lower-b)/q)
            i = bisect_left(grid,need)
            if i==len(grid):
                return 'no',None,step
            new.append(grid[i])
        if tuple(new)==gains:
            return 'yes',(curve,list(zip(base,gains))),step
        gains = tuple(new)
    return 'unknown',None,budget


def search(rows,t,grid,first,budget=100000):
    """First baseline decision, global decision, tuple count, effort, witness."""
    if (len(grid)<2 or grid[0]!=0 or F(1) not in grid or
        any(x>=y for x,y in zip(grid,grid[1:])) or
        not rows or len(first)!=len(rows) or any(b not in grid for b in first) or
        len(rows[0])<2 or any(len(r)!=len(rows[0]) or min(r)<=0 for r in rows)
        or not 0<=t<1 or budget<1):
        raise ValueError('invalid grid or observations')
    grid = tuple(map(F,grid))
    first = tuple(map(F,first))
    bounds = [[(F(v)*(1-t),F(v)*(1+t)) for v in r] for r in rows]
    initial,answer,steps = fixed(bounds,first,grid,budget)
    tried = 1
    if initial!='no':
        return initial,initial,tried,steps,answer
    groups = [grid[bisect_left(grid,r[0][0]):bisect_right(grid,min(u for _,u in r))]
              for r in bounds]
    for base in product(*groups):
        if base==first:
            continue
        if steps==budget:
            return initial,'unknown',tried,steps,None
        status,answer,n = fixed(bounds,base,grid,budget-steps)
        tried += 1
        steps += n
        if status!='no':
            return initial,status,tried,steps,answer
    return initial,'no',tried,steps,None
