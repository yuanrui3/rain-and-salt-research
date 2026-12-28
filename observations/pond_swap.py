"""How many balanced changes to the humidity ordering reverse a comparison?"""
from itertools import combinations
from pathlib import Path
import runpy
import numpy as np
from preview_light import setup,images
from pond_delay import short
from pond_pairing import scores

HERE = Path(__file__).resolve().parent
MARGIN = 1e-18


def frontier(cost,order):
    n = len(order)
    m = n//2
    start = order[:m]
    rest = order[m:]
    base = (sum(cost[start,1])+sum(cost[rest,0]))/n
    delta = cost[:,1]-cost[:,0]
    def gains(r):
        a = np.sort(-delta[start[m-r:]])[::-1]
        b = np.sort(delta[rest[:r]])[::-1]
        return base+np.r_[0.,np.cumsum(a+b)]/n
    curve = gains(m)
    restricted = np.array([max(gains(r)) for r in range(m+1)])
    # Independent recurrence on the original costs, indexed by count flipped.
    def best(group,initial):
        dp = np.array([0.])
        for i in group:
            keep = np.r_[dp+cost[i,initial],-np.inf]
            flip = np.r_[-np.inf,dp+cost[i,1-initial]]
            dp = np.maximum(keep,flip)
        return dp
    check = (best(start,1)+best(rest,0))/n
    np.testing.assert_allclose(curve,check,atol=1e-21,rtol=1e-11)
    for r in range(m+1):
        keep = sum(cost[start[:m-r],1])+sum(cost[rest[r:],0])
        optimum = max(best(start[m-r:],1)+best(rest[:r],0))
        assert abs((keep+optimum)/n-restricted[r])<1e-20
    return curve,restricted


def toy():
    cost = 6*np.array([[0.,1.],[2.,-2.],[0.,3.],[0.,3.],[1.,4.],[0.,1.]])
    order = np.array([3,0,1,5,4,2])
    curve,radius = frontier(cost,order)
    choices = []
    for c in combinations(range(6),3):
        changed = set(c)^set(range(3))
        r = max([0]+[3-i if i<3 else i-2 for i in changed])
        value = sum(cost[k,int(i in c)] for i,k in enumerate(order))/6
        choices.append((len(changed)//2,r,value))
    for i in range(4):
        assert abs(curve[i]-max(v for a,b,v in choices if a==i))<1e-12
        assert abs(radius[i]-max(v for a,b,v in choices if b<=i))<1e-12


def main():
    toy()
    data,e,gate = setup()
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    humidity = e[::2,9]
    order = np.argsort(-humidity,kind='stable')
    a,b = next((x,y) for model,label,x,y in data if (model,label)==('learned','commit'))
    left,right = images(a,e,gate,shade),images(b,e,gate,shade)
    archive = (HERE/'pond-pairing.txt').read_text().splitlines()
    print('frost matched crossed baseline swaps before after maximum radius humidity_span')
    for mode in ('byte','raw'):
        x,y = left[mode],right[mode]
        xs = short(a,e,gate,shade,mode,x[2])
        ys = short(b,e,gate,shade,mode,y[2])
        costs = np.stack([scores(xs,ys),scores(x,y)],axis=-1)
        for i,m in enumerate(('FF','RR')):
            for j,c in enumerate(('FR','RF'),2):
                curve,restricted = frontier(costs[i]-costs[j],order)
                row, = [s.split() for s in archive if s.startswith(f'commit {mode} {m} {c} ')]
                np.testing.assert_allclose([curve[0],max(curve)],[float(row[4]),float(row[8])],
                                           rtol=1e-9,atol=1e-20)
                assert curve[0]<0
                hits = np.flatnonzero(curve>MARGIN)
                eligible = np.flatnonzero(restricted>MARGIN)
                assert bool(len(hits))==bool(len(eligible))
                if len(hits):
                    k,r = hits[0],eligible[0]
                    span = humidity[order[82-r]]-humidity[order[81+r]]
                    print(mode,m,c,f'{curve[0]:.10e}',k,f'{curve[k-1]:.10e}',
                          f'{curve[k]:.10e}',f'{max(curve):.10e}',r,f'{span:.6f}')
                else:
                    print(mode,m,c,f'{curve[0]:.10e}','none - -',f'{max(curve):.10e}','- -')


if __name__=='__main__':
    main()
