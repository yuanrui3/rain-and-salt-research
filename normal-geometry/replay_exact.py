"""Independent dyadic sign audit on stored endpoints and fixed weights."""
from itertools import combinations
from math import comb
import numpy as np
from replay_repair import fixture
from replay_source import render,collect,gap


def integers(x):
    pairs = [float(v).as_integer_ratio() for v in x.flat]
    d = max(b for _,b in pairs)
    assert all(d%b==0 for _,b in pairs)
    return np.array([a*(d//b) for a,b in pairs],dtype=object).reshape(x.shape)


def contributions(fields,w):
    result = []
    for i,multiplier in enumerate(w):
        n = r = 0
        for arm,sign in enumerate((-1,1)):
            for site in range(16):
                for c in range(4):
                    a,b,d,e = fields[arm,i,:,site,c]
                    value = sign*(a+e-b-d)**2
                    if c==3:
                        r += value
                    else:
                        n += value
        result.append((multiplier*n,multiplier*r))
    return result


def audit(w,low,high):
    multipliers = integers(w)
    a,b = [contributions(y,multipliers) for y in integers(np.stack((low,high)))]
    n,r = map(sum,zip(*a,strict=True))
    diff = [(u-x,v-y) for (x,y),(u,v) in zip(a,b,strict=True)]
    assert all(type(z) is int for row in diff for z in row)
    assert n<0 and r<0 and min(map(sum,zip(*b,strict=True)))>0
    single = []
    print('k tried successful normal_ties rough_ties')
    for k,expected in enumerate((0,8,1193,89587)):
        count = ok = tn = tr = 0
        for ids in combinations(range(len(w)),k):
            x,y = n,r
            for i in ids:
                u,v = diff[i]
                x += u
                y += v
            count += 1
            tn += x==0
            tr += y==0
            if x>0 and y>0:
                ok += 1
                if k==1:
                    single.append(ids[0])
        print(k,count,ok,tn,tr)
        assert ok==expected and count==comb(len(w),k)
    lost = total = 0
    for i in single:
        for j in range(len(w)):
            if i==j:
                continue
            total += 1
            lost += n+diff[i][0]+diff[j][0]<=0 or r+diff[i][1]+diff[j][1]<=0
    print('revoked',lost,total)
    return single[0]


def rerender(i,w,low,high):
    rows = collect()
    data = []
    for arm in ('main','both'):
        c,x,g = rows['own',arm][0]
        f = np.floor(8191*x+.5)/8191
        f[i] = x[i]
        data.append((c,f,g))
    fields = np.stack(render(data,4,False))
    expected = low.copy()
    expected[:,i] = high[:,i]
    np.testing.assert_array_equal(fields,expected)
    scores = [gap(fields,w,j) for j in (slice(3),slice(3,4))]
    np.testing.assert_allclose(scores,[.145533722,.741925630],atol=1e-8,rtol=0)
    print('rerender',*(f'{x:.9f}' for x in scores))


if __name__=='__main__':
    original = fixture()
    rerender(audit(*original),*original)
