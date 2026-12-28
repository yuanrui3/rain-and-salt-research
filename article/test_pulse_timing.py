"""Check every numerical example in the delayed-action reader."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAT = HERE.parent/'heat-action'


def rows(stem):
    return [r.split() for r in (HEAT/(stem+'.txt')).read_text().splitlines()]


def verify(text,guide):
    assert '[What should a save remember before a future action?](PulseTiming.md)' in guide
    data = rows('delayed')
    start = next(i for i,row in enumerate(data) if row[:2]==['air','-4'])
    selected = {r[0]:r for r in data[start:] if r[1]=='12'}
    assert selected['none'][4]==selected['clear'][4]=='0'
    n,stamp = map(int,selected['pulse'][4:6])
    assert (n,stamp)==(351,2710) and stamp-1800>900
    assert len(range(1800,7201,10))==541
    grad = {int(r[1]):int(r[3]) for r in rows('delayed-fraction') if r[0]=='-4'}
    assert grad=={16:2,32:0}
    assert ['choices','2000','messages','2001','bits','11'] in rows('pulse-menu')
    assert (n+1)//2==176 and F(n,4*88)<1<F(n,4*87)
    assert rows('pulse-mean')[-1]==['at','most','one','88','88']
    clock = rows('pulse-clock')
    assert ['first','any','and','K88','88','175'] in clock
    ratings = {int(r[0]):F(r[2]) for r in clock if r[0].isdigit()}
    assert ratings[176]==F(n,4*88) and ratings[256]>1
    period = rows('pulse-period')
    assert period[0]==['sufficient','825','first','175','permanent','765']
    tests = {int(r[0]):F(r[1]) for r in period[2:]}
    assert tests[175]<1 and tests[764]>1>tests[765]
    for phrase in ('−4 °C','2 × 10⁻¹²','351 of 541','2,710 seconds','over 15 minutes',
                   'Without a pulse','32-bit','16-bit cell two timestamps',
                   'two-millisecond','2,000 possible','2,001 distinct','at least 176',
                   'independently and uniformly','88 possible messages','175 bins',
                   'At 256 it fails','At 765 bins','764 clock bins','With 176 bins',
                   'actual state and the visible output separately','every ten seconds',
                   'no estimate of engine storage'):
        assert phrase in text,phrase


if __name__=='__main__':
    paper = (HERE/'PulseTiming.md').read_text()
    guide = (HERE/'Evidence.md').read_text()
    verify(paper,guide)
    for old in ('2,001 distinct','351 of 541','At 765 bins','independently and uniformly'):
        try:
            verify(paper.replace(old,'?'),guide)
        except AssertionError:
            continue
        raise AssertionError('missed altered reader claim')
