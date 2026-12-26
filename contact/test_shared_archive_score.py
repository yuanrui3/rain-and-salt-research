"""Only short invented grids and mock counts."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from shared_archive_score import common, report, summary
from action_count import count

for n in range(1,4):
    tables = list(product(range(2),repeat=n+1))
    for a,b in product(tables,repeat=2):
        for h in (0,1):
            c = common([a,b],1,h)
            assert c==common([b,a],1,h)==common([a,b,a],1,h)
            assert common([a,a],1,h)==count(a,h)
            assert c==count(tuple(3*x+y for x,y in zip(a,b)),h)
assert summary(4,[3,3,3])==(3,4,2,5559932,5,6)
for m,c,word in [(4194304,4194305,'met'),(4194304,4194304,'missed'),
                 (4194305,5559936,'missed')]:
    out = StringIO()
    with redirect_stdout(out):
        report({('neural',8,0):summary(c,[m]*16)})
    assert f'horizon zero {word} the width criterion' in out.getvalue()
print('Site permutations, duplicate channels, product widths and thresholds passed.')

from shared_archive_audit import verify
keys = list(product(('neural','analytic','base'),(8,12),(0,1)))
prior = '\n'.join(f'| {mode} | {bits} | {h} | {i} | 2 | 3 | 1 | 2 |'
                  for mode,bits,h in keys for i in range(16))
out = StringIO()
with redirect_stdout(out):
    report({key:summary(4+key[2],[3]*16) for key in keys})
text = out.getvalue()
verify(text,prior)
for old,new in [('5559932','5559931'),('26 | 32','27 | 32'),('missed','met')]:
    assert old in text
    try:
        verify(text.replace(old,new,1),prior)
    except AssertionError:
        continue
    raise AssertionError('Altered report accepted')
print('Invented table and report mutations checked.')
