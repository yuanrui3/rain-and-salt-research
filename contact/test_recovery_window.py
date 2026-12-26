"""Enumerate the reachable functions by closing explicit tables under unit steps."""
from itertools import product
from recovery_window import Transfer, size, window, index, decode


def reachable(n):
    queue = [tuple(range(n+1))]
    seen = set(queue)
    for row in queue:
        for step in (-1,1):
            next_row = tuple(min(n,max(0,x+step)) for x in row)
            if next_row not in seen:
                seen.add(next_row)
                queue.append(next_row)
    return seen


def table(f):
    return tuple(map(f,range(f.cap+1)))


for n in range(11):
    actual = reachable(n)
    forms = {Transfer(n,0,l,0) for l in range(n+1)}
    for w in range(1,n+1):
        for s,l in product(range(n-w+1),repeat=2):
            f = Transfer(n,s,l,w)
            assert window(n,(-s,n-w,w-n,l)) == f
            forms.add(f)
    assert len(forms) == len(actual) == size(n)
    assert {table(f) for f in forms} == actual
    assert {index(f) for f in forms} == set(range(size(n)))
    for f in forms:
        assert decode(n,index(f)) == f
        for g in forms:
            assert table(f.then(g)) == tuple(g(y) for y in table(f))

assert window(3,(3,-3))(0) == 0
assert window(3,(-3,3))(0) == 3
assert window(3,(8,-1)) == Transfer(3,0,2,0)
assert window(3,(-8,1)) == Transfer(3,0,1,0)
for invalid in (lambda: window(-1,()),lambda: window(2,(.5,)),
                lambda: Transfer(3,1,0,0),lambda: window(2,()).then(window(3,()))):
    try:
        invalid()
    except ValueError:
        continue
    raise AssertionError('Invalid transfer accepted')
print('All reachable maps and compositions agree for caps 0 through 10.')

assert size(255) == 5559936 and (size(255)-1).bit_length() == 23
for w in range(256):
    for s in (0,255-w) if w else (0,):
        for l in (0,255-w):
            f = Transfer(255,s,l,w)
            assert decode(255,index(f)) == f
for k in (-1,size(255),2**23-1):
    try:
        decode(255,k)
    except ValueError:
        continue
    raise AssertionError('Invalid label accepted')
