"""Generate function tables without using the composition law."""
from itertools import product
from contrast_window import count, label, interval, response
from recovery_window import window


for n in range(9):
    rows = {tuple(range(n+1)):()}
    queue = list(rows)
    for row in queue:
        for d in (-1,1):
            dest = tuple(min(n,max(0,a+d)) for a in row)
            if dest not in rows:
                rows[dest] = rows[row]+(d,)
                queue.append(dest)
    seen = {}
    for row,steps in rows.items():
        code = label(window(n,steps))
        truth = tuple(a-b for a,b in product(row,repeat=2))
        assert seen.setdefault(code,truth) == truth
        assert truth == tuple(response(n,code,x,y) for x,y in product(range(n+1),repeat=2))
    assert len(set(seen.values())) == count(n)
    assert set(seen) == set(range(count(n)))

n = 255
assert count(n)==32641 and (count(n)-1).bit_length()==15
assert {interval(n,k) for k in range(count(n))} == {(0,0)} | {
    (x,y) for x in range(n) for y in range(x+1,n+1)}
f = window(3,(1,-1))
g = window(3,(1,))
later = window(3,(1,))
assert label(f)==label(g)
assert (f(2)-f(0),g(2)-g(0))==(2,2)
assert (later(f(2))-later(f(0)),later(g(2))-later(g(0)))==(2,1)
print('Checked all state pairs at caps 0 through 8 and all labels at cap 255.')

# Distinguish every nonconstant table by its response after all upward shifts.
for n in range(9):
    signatures = set()
    for k in range(count(n)):
        s,end = interval(n,k)
        w = end-s
        for low in range(n-w+1):
            row = [low+min(w,max(0,x-s)) for x in range(n+1)]
            signature = tuple(min(n,b+d)-min(n,a+d) for d in range(n+1)
                              for a,b in zip(row,row[1:]))
            signatures.add(signature)
    assert len(signatures) == 1+n*(n+1)*(2*n+1)//6
print('Upward continuations distinguish all nonconstant maps through cap 8.')

from pathlib import Path
paper = (Path(__file__).resolve().parents[1]/'PAPER.md').read_text()
assert (sum(w*w for w in range(1,256))).bit_length() == 23
assert 'needs 15 bits to answer the final signed difference for any starting pair' in paper
assert 'needs 23 bits if the same question can follow any further shared sequence' in paper
assert 'assumes prescribed increments' in paper
