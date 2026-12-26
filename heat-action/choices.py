"""Grid-only construction. The caller certifies distinct switches of each key."""
from bisect import bisect_right
from collections import defaultdict
from typing import NamedTuple


class Plan(NamedTuple):
    points: tuple
    witnesses: tuple
    obstruction: object


def events(source,m,s,mode):
    if mode not in ('original','separate','paired'):
        raise ValueError('Unknown condition')
    if type(m)!=int or type(s)!=int or not 0<s<m:
        raise ValueError('Invalid translation')
    out = []
    for cell,f,t in source:
        if not all(type(n)==int for n in (cell,f,t)) or not 0<=cell<m:
            raise ValueError('Invalid event')
        key = (f,t)
        out.append((cell,key+(0,) if mode=='separate' else key))
        if cell>=s and mode!='original':
            out.append((cell-s,key+(1,) if mode=='separate' else key))
    return sorted(out)


def minimum(rows):
    last,points,witnesses = {},[],[]
    previous = -1
    for cell,key in rows:
        if cell<previous or cell<0:
            raise ValueError('Unordered ranks')
        previous = cell
        if key in last:
            a = last[key]
            if cell==a:
                return Plan((),(),(cell,key))
            if not points or points[-1]<=a:
                points.append(cell)
                witnesses.append((a+1,cell,key))
        last[key] = cell
    return Plan(tuple(points),tuple(witnesses),None)


def violations(rows,points):
    if any(p<=0 for p in points) or any(x>=y for x,y in zip(points,points[1:])):
        raise ValueError('Expected increasing interior points')
    buckets = defaultdict(list)
    for cell,key in rows:
        buckets[bisect_right(points,cell),key].append(cell)
    count = sum(len(v)>1 for v in buckets.values())
    first = min(((i,k,*sorted(v)[:2]) for (i,k),v in buckets.items() if len(v)>1),default=None)
    return max(map(len,buckets.values()),default=0),count,first
