"""A shared direction for perturbing two RMS rankings at once."""
import numpy as np
from replay_margin import collect,encode,decode,verify,gap


def greedy(a,b,z):
    # Maximize b.u subject to a.u >= z and |u_i| <= 1.
    u = np.where(b<0,-1.,1.)
    u[(a==0)&(b==0)] = 0.
    need = z-a@u
    indices = np.flatnonzero(a*u<0)
    for i in sorted(indices,key=lambda j:abs(b[j]/a[j])):
        if need<=0:
            break
        amount = min(need,2*abs(a[i]))
        u[i] += amount/a[i]
        need -= amount
    return u


def solve(a,b):
    a,b = a/a.sum(),b/b.sum()
    roots = [-y/(x-y) for x,y in zip(a,b,strict=True) if x!=y and x*y<0]
    def value(t):
        return np.abs(t*a+(1-t)*b).sum()
    t = min([0.,1.,*roots],key=value)
    v = value(t)
    lo,hi = 0.,np.abs(a).sum()+np.abs(b).sum()
    for _ in range(60):
        z = (lo+hi)/2
        u = greedy(a,b,z)
        if min(a@u,b@u)>=z-1e-12:
            lo = z
        else:
            hi = z
    assert abs(lo-v)<1e-8 and v>=1-1e-8
    u = np.clip(greedy(a,b,v),-1,1)
    assert abs(min(a@u,b@u)-v)<1e-8
    w = 1-u/v
    assert min(w)>=-1e-8 and max(abs(w-1))<=1/v+1e-8
    assert max(a@w,b@w)<=1e-8 and sum(w)>0
    return 1/v,u


def main():
    for a,b in [([2,-1,0],[2,-1,0]),([1,0,0],[0,1,0]),([3,-1,-1],[-1,3,-1])]:
        solve(np.array(a,dtype=float),np.array(b,dtype=float))
    rows = collect()
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    axes = (slice(3),slice(3,4))
    original = [verify(ref,j) for j in axes]
    assert all(d.sum()>0 for d,_ in original)
    bound = min(r for _,r in original)
    print('bits simultaneous_radius original_bound example_radius original_N original_R replay_N replay_R')
    for bits in (12,13,14,16):
        fields = decode(encode(data,bits,4),bits,4)[0]
        vectors = [verify(fields,j)[0] for j in axes]
        assert all(x.sum()>0 for x in vectors)
        r,u = solve(*vectors)
        assert r<1
        assert abs(max(gap(fields,1-r*u,j) for j in axes))<1e-8
        values = [r,bound]
        if r<bound:
            h = (r+bound)/2
            w = 1-h*u
            scores = [gap(x,w,j) for x in (ref,fields) for j in axes]
            assert min(scores[:2])>0>max(scores[2:])
            values.extend([h,*scores])
        print(bits,*(f'{x:.9f}' for x in values))


if __name__=='__main__':
    main()
