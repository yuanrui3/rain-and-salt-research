"""Action uncertainty conditional on a shared calibration transcript."""
from math import cos,sin,tanh,hypot,tau
from itertools import product
import numpy as np
from anchor_phase import phase_codes,reference,replay,GROUPS
from test_anchor_phase import edge_sets

TOL = 1e-12


def scalar(mode,seed,index,level):
    f = level/16
    x,y = reference.POINTS[index]
    phases = np.random.default_rng(seed).random(4)*tau
    angles = [tau*(a*(x+8.5)/17+b*(y+6.5)/13)+p
              for (a,b,_),p in zip(reference.WAVES,phases,strict=True)]
    if mode=='neural':
        values = list(map(sin,angles))+list(map(cos,angles))+[2*f-1]
        for layer in '123':
            w,b = replay.NET['w'+layer],replay.NET['b'+layer]
            values = [float(t)+sum(float(k)*v for k,v in zip(col,values,strict=True))
                      for col,t in zip(w.T,b,strict=True)]
            if layer!='3':
                values = list(map(tanh,values))
    else:
        h = dx = dy = 0.
        for (a,b,w),p in zip(reference.WAVES,angles,strict=True):
            h += w*cos(p)
            dx += a*w*sin(p)/hypot(a,b)
            dy += b*w*sin(p)/hypot(a,b)
        ridge = tanh(3.2*h+1.8*f-.9)
        scale = .65+.73*(1-ridge**2)
        values = dx*scale,dy*scale,.68*ridge+.22*cos(angles[2])*sin(angles[0])
    u,v,r = [f*min(1.5,max(-1.5,t)) for t in values]
    d = hypot(.14*u,.14*v,1)
    return .14*u/d,.14*v/d,1/d,min(1.,max(.04,.09+.42*f+.16*r))


def actions(x):
    return min(16,x+8),x//2,max(0,x-4),0


def effects(mode,seed,s,x):
    levels = np.array([x,*actions(x)])
    z = levels/16
    y = replay.evaluate(replay.UV[[s]*5],z,seed,z>0,replay.NET,mode=mode)
    np.testing.assert_allclose(y,[scalar(mode,seed,s,k) for k in levels],rtol=0,atol=TOL)
    data = np.column_stack((levels,y[:,3],y[:,:3]))
    return data[1:]-data[0]


def main():
    for mode in ('neural','reference'):
        rows = []
        sites = []
        for seed in range(100,261):
            q,diff = phase_codes(mode,seed)
            assert diff==0
            for a,b,separators in edge_sets(q):
                if separators:
                    continue
                sites.append((seed,a,b))
                center = next(k for k,g in enumerate(GROUPS) if a in g and b in g)
                for i,j in product(range(17),repeat=2):
                    if i==j or abs(q[a,i]-q[b,j])>2:
                        continue
                    left,right = q[a,[*range(17),i]],q[b,[*range(17),j]]
                    common = (left+right)//2
                    assert np.all(abs(left-common)<=1) and np.all(abs(right-common)<=1)
                    assert all((max(0,x-16)+i,max(0,x-16)+j)==(i,j) for x in range(17))
                    print('case',mode,seed,center,a,b,i,j,*common)
                    x,y = effects(mode,seed,a,i),effects(mode,seed,b,j)
                    delta = x-y
                    delta[:,2] = np.linalg.norm(delta[:,2:],axis=1)
                    rows.append(abs(delta[:,:3])/2)
                    for block in (slice(1),slice(1,2),slice(2,None)):
                        u,v = x[:,block],y[:,block]
                        norm = lambda z:np.linalg.norm(z,axis=1)
                        for t in (0,.5,1,2):
                            point = u+t*(v-u)
                            assert np.all(norm(u-point)+norm(v-point)>=norm(u-v)-TOL)
                            if t==.5:
                                np.testing.assert_allclose(norm(point-u),norm(u-v)/2,rtol=0,atol=TOL)
                                np.testing.assert_allclose(norm(point-v),norm(u-v)/2,rtol=0,atol=TOL)
                    for k,line in enumerate(delta[:,:3]):
                        print('effect',k,*(f'{v:.12f}' for v in (*line,*rows[-1][k])))
        assert sites==([(251,159,161)] if mode=='neural' else [(142,68,81),(251,190,192)])
        for k,name in enumerate(('add','half','dry','clear')):
            for col,channel in enumerate(('level','rough','normal')):
                vals = np.array(rows)[:,k,col]
                print('radius',mode,name,channel,len(vals),sum(vals>TOL),f'{min(vals):.12f}',f'{max(vals):.12f}')


if __name__=='__main__':
    main()
