"""Exact shortest common calibration sequences through four readings."""
from itertools import permutations
from math import perm
import numpy as np
from anchor_phase import phase_codes,A,B,LEVELS
from anchor_bias import solve,choices


def records():
    rows = []
    locations = []
    for mode in ('neural','reference'):
        for seed in range(100,261):
            q,diff = phase_codes(mode,seed)
            assert not diff and q.min()>0 and q.max()<255
            assert np.all(np.diff(np.sort(q,axis=1),axis=1)>2)
            u,v = q[A],q[B]
            d = v[:,None,:]-u[:,:,None]
            eligible = abs(d)<=2
            eligible[:,LEVELS,LEVELS] = False
            edge,i,j = np.nonzero(eligible)
            gaps = np.column_stack(((v-u)[edge],d[edge,i,j]))
            rows.append(gaps.astype(np.int16))
            locations.append((mode,seed,len(edge)))
    return np.vstack(rows),locations


def bits(mask):
    return int.from_bytes(np.packbits(mask,bitorder='little').tobytes(),'little')


def search(g):
    points = [bits(abs(x)<=2) for x in g.T]
    transitions = {(i,j):points[i]&points[j]&bits(abs(g[:,i]-g[:,j])<=2)
                   for i in LEVELS for j in range(18) if i!=j}
    print('length tested solved minimum first_best')
    for length in range(5):
        minimum = len(g)+1
        solved = tested = 0
        for order in permutations(LEVELS,length):
            live = points[-1]
            for i,j in zip(order,(*order[1:],17)):
                live &= transitions[i,j]
                if not live:
                    break
            count = live.bit_count()
            solved += count==0
            tested += 1
            if count<minimum:
                best,minimum = order,count
        assert tested==perm(17,length)
        print(length,tested,solved,minimum,*best)
        if solved:
            break
    return best,minimum


def audit(g,locations,order):
    # Independent reachable error pairs. Translate the gaps onto interior codes.
    sub = g[:,(*order,17)]
    point = np.all(abs(sub)<=2,axis=1)
    path = point&np.all(abs(np.diff(sub,axis=1))<=2,axis=1)
    for row,ok in zip(sub[point],path[point],strict=True):
        options = [choices(128,128+int(x)) for x in row]
        assert (solve(options,1) is not None)==ok
    start = 0
    for mode,seed,n in locations:
        block = slice(start,start+n)
        print(mode,seed,n,int(point[block].sum()),int(path[block].sum()))
        start += n
    assert start==len(g)
    print('total',len(g),int(point.sum()),int(path.sum()))
    return int(path.sum())


def main():
    g,locations = records()
    order,minimum = search(g)
    print('chosen mode phase target_close independent step_limited')
    assert audit(g,locations,order)==minimum
    print('fixed_5_13 mode phase target_close independent step_limited')
    audit(g,locations,(5,13))


if __name__=='__main__':
    main()
