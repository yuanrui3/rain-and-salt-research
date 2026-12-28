"""Which squared drift rankings follow from the input identities alone?"""
from fractions import Fraction as F
from itertools import combinations
from collections import Counter
from hashlib import sha256
from drift_order_keys import weights
from drift_order_pairs import HERE,get_fields

PLAN = '89f4489dcdb27a0ee8e77ca9f943d94ae5f6d10f54f282b62c1e72a5f4dbae72'


def matrix(pairs):
    keys = sorted({k for pair in pairs for row in pair for k in row if k[0]!=0})
    index = {k:j for j,k in enumerate(keys)}
    form = Counter()
    for pair in pairs:
        for sign,row in zip((-1,1),pair,strict=True):
            w = weights(row)
            for i,a in w.items():
                for j,b in w.items():
                    if i in index and j in index:
                        form[index[i],index[j]] += sign*a*b
    return keys,{k:x for k,x in form.items() if x}


def product(g,u,v):
    return sum((a*b*g.get((i,j),0) for i,a in u.items() for j,b in v.items()),F(0))


def add(u,v,c):
    w = u.copy()
    for i,b in v.items():
        w[i] = w.get(i,0)+c*b
    return {k:x for k,x in w.items() if x}


def diagonalize(n,g):
    for (i,j),x in g.items():
        assert g[j,i]==x and 0<=i<n and 0<=j<n
    work = [{i:F(1)} for i in sorted({i for i,j in g})]
    columns,diag = [],[]
    while work:
        pivot = next((i for i,u in enumerate(work) if product(g,u,u)),None)
        if pivot is None:
            pair = next(((i,j) for i,j in combinations(range(len(work)),2)
                         if product(g,work[i],work[j])),None)
            if pair is None:
                break
            i,j = pair
            work[i] = add(work[i],work[j],1)
            pivot = i
        u = work.pop(pivot)
        scale = product(g,u,u)
        columns.append(u)
        diag.append(scale)
        work = [add(v,u,-product(g,u,v)/scale) for v in work]
    columns += work
    diag += [F(0)]*len(work)
    unused = set(range(n))-{i for i,j in g}
    columns.extend({i:F(1)} for i in sorted(unused))
    diag += [F(0)]*len(unused)
    assert len(columns)==len(diag)==n
    return columns,diag


def direct(pairs,lookup):
    def response(row):
        e,f,l,h = [lookup.get(k,0) for k in row]
        return (l-h)-(e-f)
    return sum(response(b)**2-response(a)**2 for a,b in pairs)


def analyze(pairs):
    keys,g = matrix(pairs)
    columns,diag = diagonalize(len(keys),g)
    for u,v in zip(columns,diag,strict=True):
        assert direct(pairs,{keys[j]:a for j,a in u.items()})==v
    return keys,g,columns,diag


def inertia(diag):
    return sum(x>0 for x in diag),sum(x<0 for x in diag),diag.count(0)


def indicators(keys,g,pairs,sign):
    for size in (1,2):
        for choice in combinations(range(len(keys)),size):
            value = sum(g.get((i,j),0) for i in choice for j in choice)
            if sign*value>0:
                lookup = {keys[j]:1 for j in choice}
                assert direct(pairs,lookup)==value
                assert direct(pairs,{k:F(1,4)+F(int(k in lookup),2)
                                     for pair in pairs for row in pair for k in row})==F(value,4)
                return ','.join(map(str,choice)),value
    return '-',0


def main():
    assert __debug__ and sha256((HERE/'DriftOrderFormPlan.md').read_bytes()).hexdigest()==PLAN
    _,_,arms = get_fields(True)
    pairs = list(zip(*arms,strict=True))
    counts = Counter(inertia(analyze([p])[-1]) for p in pairs)
    print('local positive negative zero pairs')
    for k,v in sorted(counts.items()):
        print('class',*k,v)
    keys,g,cols,diag = analyze(pairs)
    print('pool',*inertia(diag),'keys',len(keys),'nonzero_entries',len(g))
    for sign in (-1,1):
        ids,value = indicators(keys,g,pairs,sign)
        print('indicator',sign,ids,value)
        if ids!='-':
            for j in map(int,ids.split(',')):
                gate,code = keys[j]
                print('key',j,gate.hex(),code)
        elif any(x*sign>0 for x in diag):
            i = next(i for i,v in enumerate(diag) if sign*v>0)
            values = cols[i]
            peak = max(map(abs,values.values()))
            lookup = {k:F(1,2)+values.get(j,0)/(4*peak) for j,k in enumerate(keys)}
            lookup[0.,0] = F(1,2)
            assert direct(pairs,lookup)==diag[i]/(16*peak**2)
            print('column',i,diag[i],peak)


if __name__=='__main__':
    main()
