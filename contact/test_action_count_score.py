"""Check only invented integer tables and deliberately altered reports."""
from itertools import product
from contextlib import redirect_stdout
from io import StringIO
from action_count_score import paired, report, width
from action_count_audit import verify, bits

for k in range(23):
    assert bits(2**k)==width(2**k)==k
    assert bits(2**k+1)==width(2**k+1)==k+1
for table in product(range(3),repeat=5):
    paired(table)
assert paired((1,)*6)==((1,1),(1,1))
for n in (8,9):
    data = {key:[(4,5)]*n+[(5,6)]*(16-n)
            for key in product(('neural','analytic','base'),(8,12),(0,1))}
    out = StringIO()
    with redirect_stdout(out):
        report(data)
    text = out.getvalue()
    verify(text)
    for x,y in [('4 | 5 | 2 | 3','4 | 5 | 3 | 3'),('16 | '+str(n)+' | 0 | 0','15 | 0 | 0 | 0'),
                ('15 | 5 | 6','14 | 5 | 6'),('of 16 sites','of 15 sites')]:
        assert x in text
        try:
            verify(text.replace(x,y,1))
        except AssertionError:
            continue
        raise AssertionError('Alteration accepted')
print('Integer widths, paired counts, decision threshold and report mutations passed.')
