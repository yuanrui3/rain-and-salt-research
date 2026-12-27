"""Tuple closure, literal paired sets and explicit shifted-floor constructions."""
from itertools import product
from math import prod
import numpy as np
from shared_wash import words,shapes,joint


def saturate(n,rows):
    todo = list(rows)
    while todo:
        row = todo.pop()
        for shift in (-1,1):
            v = tuple(max(0,min(n,x+shift)) for x in row)
            if v not in rows:
                rows.add(v)
                todo.append(v)
    return rows


def actual(n,word):
    rows = saturate(n,{tuple(range(n+1))})
    for d in word:
        rows = saturate(n,{tuple(v//d for v in row) for row in rows})
    return rows


def target(n,word):
    rows = {(x,)*(n+1) for x in range(n+1)}
    for w,starts in [(1,n),*shapes(n,word)]:
        for t in range(1,starts+1):
            jumps = set(range(t,t+w*prod(word),prod(word)))
            for low in range(n+1-w):
                y = [low]
                for i in range(1,n+1):
                    y.append(y[-1]+int(i in jumps))
                rows.add(tuple(y))
    return rows


def witness(n,word):
    p = prod(word)
    x = np.arange(n+1)
    checked = 0
    for w,starts in [(1,n),*shapes(n,word)]:
        for t in {1,starts}:
            width = 1+(w-1)*p
            y = np.maximum(0,x-t+1)
            y = np.minimum(n,y+n-width)-(n-width)
            for q in word:
                assert y.max()+q-1<=n
                y = (y+q-1)//q
            for low in (0,n-w):
                z = np.minimum(n,y+low)
                assert z[0]==low and z[-1]==low+w
                assert np.array_equal(np.diff(z),np.isin(x[1:],t+p*np.arange(w)))
                checked += 1
    return checked


def main():
    for n in range(3,13):
        pairs = set()
        for k in range(5):
            for word in product((2,3),repeat=k):
                rows = actual(n,word)
                assert rows==target(n,word),(n,word)
                if n<=7:
                    pairs.update(product(rows,repeat=2))
        if n<=7:
            assert len(pairs)==joint(n,2)
    print('PASS 310 exact function sets and five paired unions')
    seq = list(words(255))
    assert len(seq)==len(set(seq))
    assert set(seq)=={w for k in range(8) for w in product((2,3),repeat=k) if prod(w)<255}
    print('PASS',len(seq),'orders',sum(witness(255,w) for w in seq),'boundary witnesses')


if __name__=='__main__':
    main()
