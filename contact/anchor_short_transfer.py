"""Fixed-order comparison on the previously inspected second phase bank."""
from itertools import product
import numpy as np
from anchor_phase import phase_codes,A,B,LEVELS

ORDERS = ((15,5),(5,15),(5,13),(13,5))


def reachable(u,v):
    options = [range(max(x,y)-1,min(x,y)+2) for x,y in zip(u,v,strict=True)]
    return any(all(abs((z[j]-d[j])-(z[j-1]-d[j-1]))<=1
                   for d in (u,v) for j in (1,2)) for z in product(*options))


def main():
    print('mode order independent step_limited failed_phases')
    for mode in ('neural','reference'):
        totals = np.zeros((4,3),int)
        intersections = np.zeros(2,int)
        for seed in range(261,389):
            q,diff = phase_codes(mode,seed)
            assert not diff and q.min()>0 and q.max()<255
            assert np.all(np.diff(np.sort(q,axis=1),axis=1)>2)
            x,y = q[A],q[B]
            d = y[:,None,:]-x[:,:,None]
            close = abs(d)<=2
            close[:,LEVELS,LEVELS] = False
            e,i,j = np.nonzero(close)
            masks = []
            for k,(a,b) in enumerate(ORDERS):
                p = y[e,a]-x[e,a]
                s = y[e,b]-x[e,b]
                t = d[e,i,j]
                possible = (abs(p)<=2)&(abs(s)<=2)
                result = possible&(abs(p-s)<=2)&(abs(s-t)<=2)
                for h in np.flatnonzero(possible):
                    u = x[e[h],[a,b,i[h]]].tolist()
                    v = y[e[h],[a,b,j[h]]].tolist()
                    assert reachable(u,v)==bool(result[h])
                totals[k] += [possible.sum(),result.sum(),int(result.any())]
                masks.append(result)
            for k in range(2):
                intersections[k] += (masks[2*k]&masks[2*k+1]).sum()
        for order,row in zip(ORDERS,totals,strict=True):
            print(mode,*order,*row)
        for k,m in enumerate(intersections):
            a,b = totals[2*k:2*k+2]
            assert a[0]==b[0]
            print(mode,*ORDERS[2*k],'shared forward_only reverse_only',m,a[1]-m,b[1]-m)


if __name__=='__main__':
    main()
