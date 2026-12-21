"""Scan consecutive deletions and check which maximizers acquire equal flags."""
from fractions import Fraction as F
from math import inf


def block(t,rows):
    limit = 0
    tight = set()
    for i in range(1,len(t)):
        for j in range(i+1,len(t)):
            separated = max(max(u,w)-min(v,z) for (u,v),(w,z) in zip(rows[i],rows[j]))
            if separated<=0:
                continue
            r = F(separated,abs(t[i]-t[j])) if t[i]!=t[j] else inf
            if r>limit:
                limit,tight = r,set()
            if r==limit:
                tight.add((i,j))
    rising = [i>0 and t[i]>t[i-1] for i in range(len(t))]
    if not limit or any(rising[i]==rising[j] for i,j in tight):
        return ()
    neighbors = {}
    for i,j in tight:
        neighbors.setdefault(i,set()).add(j)
        neighbors.setdefault(j,set()).add(i)
    for size in range(1,len(t)-1):
        for h in range(1+size,len(t)):
            p = h-size-1
            if (t[h]>t[p])!=rising[h] and any(i<=p or i>h for i in neighbors.get(h,())):
                return tuple(range(p+1,h))
    return None
