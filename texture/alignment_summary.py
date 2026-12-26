"""Write the complete grid and strict sensitivity intervals from audited scores."""
from collections import Counter
from fractions import Fraction as Q
import numpy as np
from aligned_response import GRID,TILES,WEIGHTS,vote,exact
from alignment_interval import interval


def summary(data,grid):
    lines = ['column row tile dE dI rain cold equal common disk_full clip_full disk_offset clip_offset disk_raw clip_raw']
    def write(u,v,label,z,repairs):
        lines.append(' '.join([str(u),str(v),str(label),*(format(x,'.17e') for x in z),*map(str,repairs)]))
    rows = []
    for u,v in GRID:
        o = u,v
        counts = np.zeros(6,dtype=int)
        for t in TILES:
            values,repairs = data[o,t]
            write(u,v,t,values[1,0]-values[0,0],repairs)
            counts += repairs
        write(u,v,'mean',grid[o],counts)
        rows.append(tuple(map(exact,grid[o][2:4])))
    write('all','all','mean',np.mean(list(grid.values()),axis=0),
          np.sum([counts for _,counts in data.values()],axis=0))
    equal = [(x+y)/2 for x,y in rows]
    worst = max(equal)
    ties = [f'{u},{v}' for (u,v),d in zip(GRID,equal,strict=True) if d==worst]
    lines.append('worst '+str(worst)+' '+' '.join(ties))
    for p in WEIGHTS:
        n = Counter(vote(r,p) for r in rows)
        lines.append(f'counts {p} {n[-1]} {n[0]} {n[1]}')
    for label in ('lower','higher'):
        span = interval(rows,label)
        if span is None:
            text = 'empty'
        else:
            lo,hi,a,b = span
            text = ('[' if a else '(')+str(lo)+','+str(hi)+(']' if b else ')')
        lines.append(label+' '+text)
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    from aligned_response import collect
    if not __debug__:
        raise SystemExit('Assertions required')
    print(summary(*collect()),end='')
