"""Check all reported phase rows and the classification of joint comparisons."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from phase import table


def verify():
    with redirect_stdout(StringIO()) as stream:
        table()
    saved=(ROOT/'PhaseTable.md').read_text(encoding='utf8')
    assert saved.count('| Case |')==1
    actual=stream.getvalue()
    assert saved[saved.index('| Case |'):]==actual
    rows=[tuple(map(str.strip,line.strip('|').split('|'))) for line in actual.splitlines()[2:]]
    assert len(rows)==len({r[:3] for r in rows})==96
    assert {r[:3] for r in rows if r[-1]=='yes'}=={
        ('early',rate,rule) for rate in ('0','1/2') for rule in ('recent','reverse past')}
    print('PASS 96 exact rows and four joint passes under the synthetic criteria')


if __name__=='__main__':
    assert __debug__
    verify()
