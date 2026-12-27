"""One four-row reference calibration across duration pairs."""
from itertools import combinations,product
import numpy as np
import window_gain as w

CASES = tuple(k for k in w.INDICES if k != 3)
CORNERS = np.array(list(product((-1,1),repeat=4)))
LOW,HIGH = .9e-16,1.1e-16


def coefficients():
    model = w.study.load_model()
    result = {}
    for mode in w.MODES:
        for k in w.INDICES:
            a,b,t = w.images(k,mode,model)
            u,v = [w.project(x-t,'interaction') for x in (a,b)]
            diff = np.mean((v-u)*(v+u))
            assert (w.direction(w.rms(v)-w.rms(u))=='tie') == (k==3)
            if k==3:
                continue
            assert abs(diff)>HIGH
            weights = 2*np.mean((u-v)*t,axis=1)*[-1,1,1,-1]
            result[mode,k] = -np.sign(diff)*np.r_[diff,weights]
    return result


def peak(row,e):
    return row[0]+e*np.sum(abs(row[1:]))


def combine(a,b,e):
    # Convex combination p*a+(1-p)*b. A minimum occurs at a kink or endpoint.
    choices = [0.,1.]
    for x,y in zip(a[1:],b[1:],strict=True):
        if x*y<0:
            choices.append(y/(y-x))
    return min((peak(p*a+(1-p)*b,e),p) for p in choices)


def ceiling(edges):
    for size in range(len(CASES),-1,-1):
        for ids in combinations(CASES,size):
            if not any(edge.issubset(ids) for edge in edges):
                return size


def certify(rows,modes,e):
    active = [key for key in rows if key[0] in modes]
    edges = {}
    for i in active:
        if peak(rows[i],e)<=LOW:
            edges[frozenset([i[1]])] = (i,i,1.)
    for i,j in combinations(active,2):
        key = frozenset([i[1],j[1]])
        if any(edge<=key for edge in edges):
            continue
        bound,p = combine(rows[i],rows[j],e)
        if bound<=LOW:
            edges[key] = (i,j,p)
    def evaluate(x):
        ids = tuple(k for k in CASES if all(rows[m,k]@np.r_[1.,x]>HIGH for m in modes))
        return len(ids),ids,tuple(x)
    witness = max(map(evaluate,CORNERS*e))
    control = min(sum(peak(rows[m,k],e)>1e-16 for k in CASES) for m in modes)
    return control,witness,ceiling(edges),edges


def run(check=None):
    rows = coefficients()
    for e in w.BUDGETS:
        for modes in [(w.MODES[0],),(w.MODES[1],),w.MODES]:
            control,(n,ids,x),upper,edges = certify(rows,modes,e)
            assert n<=upper<=len(CASES)
            if check:
                check(rows,modes,e,ids,x,upper,edges)
            print(e,'+'.join(modes),control,n,upper,len(edges),','.join(map(str,ids)),
                  *(f'{v:g}' for v in x))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
