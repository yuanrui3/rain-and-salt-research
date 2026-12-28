"""Nearest shared gain that admits a match on a frozen seven-byte record."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from rank_time import panels,TIMES
from rank_continuum import POSITIONS
from ring_matching import realize

LOW,ONE,HIGH = F(99,100),F(1),F(101,100)
NAMES = ('central','common','independent')


def code(x):
    assert 0<x<1
    return int(255*x+F(1,2))


def arrays(bank):
    return np.array([[[[row[-1][p][1] for p in POSITIONS] for row in side]
                      for side in bank[t]] for t in TIMES],dtype=object)


def events(x):
    base = np.empty(x.shape,dtype=np.int16)
    changes = {LOW:[],ONE:[],HIGH:[]}
    for idx in np.ndindex(x.shape):
        slope = x[idx]
        a,b = code(LOW*slope),code(HIGH*slope)
        base[idx] = code(slope)
        for v in range(a+1,b+1):
            g = F(2*v-1,510)/slope
            assert LOW<g<=HIGH and code(g*slope)==v
            changes.setdefault(g,[]).append((idx,v))
    return base,changes


def intervals(changes):
    points = sorted(changes)
    cells = []
    for left,right in zip(points,points[1:]+[HIGH]):
        if right<=ONE:
            cells.append((ONE-right,right,False,(left+right)/2,left,right))
        else:
            cells.append((left-ONE,left,True,left,left,right))
    return sorted(cells)


def collisions(box):
    # One boolean per opposing pair, intersect across coordinates.
    answer = [[] for _ in NAMES]
    lo,hi = box[...,0],box[...,1]
    for a,b in product(range(5),repeat=2):
        match = np.ones((96,96),dtype=bool)
        for p in range(7):
            match &= lo[a,0,:,p,None]<=hi[b,1,:,p]
            match &= hi[a,0,:,p,None]>=lo[b,1,:,p]
            if not match.any():
                break
        for i,j in np.argwhere(match):
            row = TIMES[a],TIMES[b],int(i),int(j)
            answer[2].append(row)
            if a==b:
                answer[1].append(row)
                if a==2:
                    answer[0].append(row)
    return answer


def witness(x,g,row):
    a,b,i,j = row
    z = []
    for left,right in zip(x[TIMES.index(a),0,i],x[TIMES.index(b),1,j],strict=True):
        c = max(code(left[0]*g),code(right[0]*g))
        for r in (left,right):
            realize(c,(r[0]*g,r[1]*g))
        z.append(c)
    return z


def main():
    assert code(F(121,510))==61
    toy = intervals([LOW,F(999,1000),ONE,HIGH])
    assert any(r[1]==F(999,1000) and not r[2] and r[3]<r[1] for r in toy)
    x = arrays(panels())
    unit,changes = events(x)
    for g in (LOW,ONE,HIGH):
        box = np.vectorize(code,otypes=[int])(x*g)
        counts = [len({r[2:] for r in rows}) for rows in collisions(box)]
        if g==ONE:
            assert not any(counts)
        print('gain',g,*counts)
    print('breakpoints',len(changes))
    above,below = unit.copy(),unit.copy()
    found = {}
    for index,(delta,bound,closed,g,left,right) in enumerate(intervals(changes)):
        if closed:
            box = above
            for idx,v in changes[left]:
                above[idx]=v
        else:
            box = below
            for idx,v in changes[right]:
                below[idx]=v-1
        for name,rows in zip(NAMES,collisions(box),strict=True):
            if rows and (name not in found or delta==found[name][0] and closed and not found[name][2]):
                z = witness(x,g,rows[0])
                found[name] = (delta,bound,closed,g,rows[0],z,index)
        if len(found)==3 and delta>max(row[0] for row in found.values()):
            break
    for name in NAMES:
        if name not in found:
            print(name,'none')
        else:
            d,b,c,g,row,z,index = found[name]
            print(name,d,b,'closed' if c else 'open',g,*row,*z,index)


if __name__=='__main__':
    main()
