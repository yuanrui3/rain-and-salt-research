"""Minimum number of patches under simultaneous sign and magnitude constraints."""
from fractions import Fraction
from itertools import combinations
from math import comb
import numpy as np
from replay_fidelity import fixture,scores,exact,direct,R


def certify(t,b,p):
    def channels(x):
        return [tuple(c) for c in zip(*x,strict=True)]
    target = channels(t)
    # Minimize signed score and bound both signs of the score error.
    def terms(rows):
        result = []
        for a,y in zip(target,channels(rows),strict=True):
            e = [z-x for z,x in zip(y,a,strict=True)]
            for v in (y,e,[-x for x in e]):
                result.append([R.denominator*x-R.numerator*abs(x) for x in v])
        return result
    first,last = terms(b),terms(p)
    start = list(map(sum,first))
    changes = [[x-y for x,y in zip(u,v,strict=True)] for u,v in
               zip(zip(*last,strict=True),zip(*first,strict=True),strict=True)]
    bounds = [min(start[j+1:j+3]) for j in (0,3)]
    scales = [sum(col)*R.denominator for col in target]
    def check(ids):
        y = start.copy()
        for i in ids:
            d = changes[i]
            for j in range(6):
                y[j] += d[j]
        if any(y[j]<=0 or min(y[j+1:j+3])<=bounds[a] for a,j in enumerate((0,3))):
            return None
        return max(Fraction(-min(y[j+1:j+3]),scales[a]) for a,j in enumerate((0,3)))
    return check


def floating(norm):
    x,y,z = norm
    def sums(a):
        return np.stack([a,abs(a),a-x,abs(a-x)],axis=0)
    base = sums(y)
    start = base.sum(axis=2)
    change = sums(z)-base
    bound = abs(start[2])+float(R)*start[3]
    def test(ids):
        d = start+change[:,:,ids].sum(axis=2)
        return bool(np.all(d[0]>float(R)*d[1]) and np.all(abs(d[2])+float(R)*d[3]<bound))
    return test


def main():
    fields,rebuild = fixture()
    v,rows = scores(fields)
    norm = v/v[0].sum(axis=1)[None,:,None]
    check = certify(*rows)
    control = floating(norm)
    print('size tested valid')
    for size in range(4):
        best = None
        n = passed = ties = 0
        for ids in combinations(range(164),size):
            obj = check(ids)
            assert control(ids)==(obj is not None)
            n += 1
            if obj is not None:
                passed += 1
                if best is None or obj<best:
                    best,winner,ties = obj,ids,1
                elif obj==best:
                    ties += 1
        assert n==comb(164,size)
        print(size,n,passed)
        if best is None:
            continue
        actual = rebuild(winner)
        expected = fields[1].copy()
        expected[:,list(winner)] = fields[2][:,list(winner)]
        np.testing.assert_array_equal(actual,expected)
        trial,_ = scores(np.stack([fields[0],actual]))
        result = direct(norm[0],trial[1]/v[0].sum(axis=1,keepdims=True))
        err,margin = exact(rows[0],[rows[2 if i in winner else 1][i] for i in range(164)])
        np.testing.assert_allclose(result,np.array([err,margin],float),atol=1e-11,rtol=0)
        assert max(err)==best
        print('bytes ties error_N error_R margin_N margin_R')
        print(7616+4*size,ties,*(f'{float(x):.10f}' for x in (*err,*margin)))
        return
    print('minimum exceeds three')


if __name__=='__main__':
    main()
