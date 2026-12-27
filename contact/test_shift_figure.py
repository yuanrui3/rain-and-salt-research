"""Check the diagram against event replay, including the small-shift limit."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
from stamp_shift_figure import render
from test_stamp_shift import events,direct

HERE = Path(__file__).resolve().parent


def audit(svg):
    root = ET.fromstring(svg)
    circles = root.findall('{*}circle')
    texts = [e.text for e in root.findall('{*}text')]
    assert len(circles)==445
    e = Q(1,256)
    assert 172*e+13*e**2<1
    assert (2*e)**2+(e+e**3)**2<Q(1,100)**2
    assert [(i,j) for i,j in product(range(-8,9),range(-6,7)) if 4*i*i+9*j*j==144]==[
        (-6,0),(0,-4),(0,4),(6,0)]
    # The lowest power's sign determines each boundary polynomial.
    for coeff in [(-48,13),(48,13),(-72,13),(72,13),
                  (-48,4,0,0,0,9),(48,4,0,0,0,9),(4,-72,0,0,9),(4,72,0,0,9)]:
        assert abs(coeff[0])>sum(abs(c)*e**k for k,c in enumerate(coeff) if k)
    for index,(u,v) in enumerate([(-e,-e),(e,e**3)]):
        total = shared = 0
        seen = set()
        for item in circles[221*index:221*(index+1)]:
            ix,dx = divmod(int(item.attrib['cx'])-250-480*index,22)
            iy,dy = divmod(276-int(item.attrib['cy']),22)
            assert dx==dy==0 and -8<=ix<=8 and -6<=iy<=6
            seen.add((ix,iy))
            x,y = ix+u,iy+v
            assert x*y and 4*x*x+9*y*y!=144
            omitted = events(x,y,False,10)
            d = events(x,y,True,10)-omitted
            r = Q(item.attrib['r'])
            if d:
                assert abs(r*r-8*d)<Q(1,10000)
                assert item.attrib['fill']==('#006d72' if omitted else '#b84b24')
            else:
                assert r==Q(8,5) and item.attrib['fill']=='#c4ccd1'
            total += d
            if omitted:
                shared += d
        assert len(seen)==221
        assert f'{shared} of {total} depth units retained' in texts
        assert f'{100*shared/total:.2f}%' in texts
        assert Q(shared,total)==[Q(52,165),Q(8,17)][index]
    assert abs(100*(Q(8,17)-Q(52,165))-Q('15.54'))<Q('.005')


def check():
    saved = (HERE/'stamp_shift.svg').read_text()
    assert render()==saved
    audit(saved)
    for broken in (saved.replace('r="8.00000"','r="7.00000"',1),
                   saved.replace('104 of 330','105 of 330')):
        try:
            audit(broken)
        except AssertionError:
            continue
        raise AssertionError('damaged diagram accepted')
    text = (HERE/'StampShift.md').read_text()
    for point,expected in [((127,127,128),(13,17,19,22)),((1,0,32),(22,19,16,13)),
                           ((64,63,64),(13,17,18,22)),((44,41,128),(21,20,20,17))]:
        assert direct(*point)[0]==expected
        assert '| '+' | '.join(map(str,expected))+' |' in text
    print("PASS 442 plotted sites, boundary polynomials, witness rows and two corruptions")


if __name__=='__main__':
    check()
