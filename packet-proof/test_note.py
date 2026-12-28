"""Verify the two tables and bounds without running a simulator or loading weights."""
import ast
import re
from fractions import Fraction as Q
from pathlib import Path

HERE=Path(__file__).resolve().parent
NOTE=HERE/'README.md'


def read(text):
    data=[]
    for line in text.splitlines():
        if line.startswith(('| First preview,','| Minute ')):
            cells=line.split('|')[2:-1]
            row=tuple(ast.literal_eval(c.strip()) for c in cells)
            assert all(type(t)==tuple and len(t)==3 and
                       all(type(n)==int and 0<=n<=255 for n in t) for t in row)
            data.append(row)
    return data


def gain(code):
    # Cubic coverage factor times frost byte one.
    u=Q(10*code-102,2295)
    assert 0<u<1
    return u*u*(3-2*u)/255


def verify(text):
    rows=read(text)
    assert len(rows)==5
    first,previous,final,ref_before,ref_after=rows
    assert first==((0,0,0),(4,2,0),(0,0,0),(3,2,0))
    assert previous==((15,5,0),(15,5,0),(14,5,0),(14,5,0))
    assert final==((33,7,1),(32,7,1),(32,7,1),(31,7,1))
    assert ref_before==((16,5,0),(15,5,0))
    assert ref_after==((33,7,1),(33,7,1))
    v=[gain(c) for c,_,_ in final]
    assert (v[0]-v[2])>(v[1]-v[3])>0
    for a,b in (v[:2],v[2:]):
        assert 18*a<66*b and 18*b<66*a
    mass=v[0]-v[1]-v[2]+v[3]
    lo,hi=Q('.18')*mass,Q('.66')*mass
    assert Q('6.5135e-8')<lo<hi<Q('2.3883e-7')
    assert Q('3.2567e-8')<lo/2
    for phrase in ('6.5135 × 10⁻⁸','2.3883 × 10⁻⁷','3.2567 × 10⁻⁸',
                   'A [g(33) − 2g(32) + g(31)] / 255','0.004116',
                   '0.17685120119307424','ten-second grid, two-second grid and continuous solution',
                   'No sample frequency','Both coarse contrasts are positive',
                   'signed drift as late minus early','signed drift is negative',
                   'replace all four coverage codes with 33','predict zero response'):
        assert phrase in text,phrase
    assert re.findall(r'\]\(([^)]+)\)',text)==[
        '../materials/ice.py','../PAPER.md','Ranking.md','../penalties/Plan.md',
        'controls.py','test_controls.py','../transition/cell.py',
        '../reachable/Reflection.md','../shelter/check.py']


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    text=NOTE.read_text(encoding='utf-8')
    verify(text)
    faults=[('4,2,0','4,1,0'),('14,5,0','15,5,0'),('31,7,1','32,7,1'),
            ('16,5,0','16,5,1'),('6.5135','6.5136'),('2.3883','2.3882'),
            ('3.2567','3.2568'),('0.004116','0.004115'),('g(31)','g(32)'),
            ('../shelter/check.py','../shelter/unknown.py'),
            ('signed drift is negative','signed drift is positive'),
            ('coverage codes with 33','coverage codes with 32')]
    for old,new in faults:
        try:
            verify(text.replace(old,new))
        except AssertionError:
            continue
        raise AssertionError(old)
    print('packet and reference tables, independent bounds and twelve mutations checked')
