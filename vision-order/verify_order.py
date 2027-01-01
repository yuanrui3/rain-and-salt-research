"""Lock the complete stationary table, word probabilities and longer-window witness."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import order
from length_check import forward
from vote import margins


def check():
    with redirect_stdout(StringIO()) as out:
        order.table()
    saved=(ROOT/'OrderTable.md').read_text(encoding='utf8')
    first='| Switch | Information |'
    assert saved.count(first)==1 and saved[saved.index(first):]==out.getvalue()
    report=(ROOT/'README.md').read_text(encoding='utf8')
    mass=order.model(F(1,4))
    for w,n in (((0,0,1,1),2016),((0,1,0,1),1504),((1,0,0,1),1632)):
        assert sum(mass[w])*32768==n
        assert tuple(F(x,32768) for x in forward(w,4))==mass[w]
    for q in order.RATES:
        rows,freq,prob,joint=order.evaluate(q)
        assert freq==prob==0
        assert joint is (None if not q else q!=F(1,2))
        if q==F(1,4):
            for values in rows.values():
                assert f'{float(values[0]):.6f}' in report
    assert margins((0,0,0,1))==(-24,104,24,24)
    for d in (16,8,4):
        group=[forward(tuple(map(int,w)),d) for w in ('00011','00101','01001','10001')]
        pooled=F(sum(b for a,b in group),sum(map(sum,group)))
        values=[F(1,d),pooled]+[F(b,a+b) for a,b in group]
        assert '| '+' | '.join(map(str,values))+' |' in report
        if d==8:
            assert pooled>F(1,2) and max(values[-2:])<F(1,2)
    print('PASS full table, grid decisions, three word masses, four- and five-bit report')


if __name__=='__main__':
    assert __debug__
    check()
