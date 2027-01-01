"""Independent integer decision check and exact reproduction of the displayed table."""
from pathlib import Path
import sys
from io import StringIO
from contextlib import redirect_stdout
from itertools import product
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from cadence import check as render_grid


def vote(bits,gaps):
    a,b=1,1
    for bit,n in zip(bits,(0,)+gaps):
        for _ in range(n):
            a,b=24*a+b,a+24*b
        if bit:
            b*=3
        else:
            a*=3
    assert a!=b
    return b>a


def check():
    with redirect_stdout(StringIO()) as output:
        render_grid()
    doc=(ROOT/'CadenceTable.md').read_text()
    assert doc[doc.index('| Gaps in ms |'):]==output.getvalue()
    baseline={w:vote(w,(5,5,5)) for w in product((0,1),repeat=4)}
    flips=0
    for gaps in product((4,5,6),repeat=3):
        changed={w for w in baseline if baseline[w]!=vote(w,gaps)}
        expected={(0,0,0,1),(1,1,1,0)} if gaps[-1]==6 else set()
        assert changed==expected
        flips+=bool(changed)
    assert flips==9
    assert vote((0,0,0,1),(4,5,6)) and not vote((0,0,0,1),(6,5,4))
    print('PASS all 27 rows, 432 decisions, 9 schedules with changes, matched 150 ms pair')


if __name__=='__main__':
    assert __debug__
    check()
