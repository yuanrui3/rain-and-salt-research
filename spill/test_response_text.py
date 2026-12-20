"""Verify the displayed table, original switch counts and separate range check."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table(rows,text):
    lines = [s for s in text.splitlines() if s.startswith('| 1/')]
    assert len(lines)==8
    entries = {tuple(v[:3]):v for v in (s.split() for s in rows[5:29])}
    assert len(entries)==24
    for line in lines:
        d,channel,*shown = [s.strip() for s in line.strip('|').split('|')]
        a,b,c = (entries[key,d,channel] for key in ('analytic','absolute','centered'))
        assert a[4]==a[5] and c[4]==c[5] and b[7:]==c[7:]
        assert a[-1]==b[-1]=='64'
        assert shown==[f'{float(s):.6f}' for s in (a[4],a[7],b[4],b[5],c[4],c[7])]
    assert len(set(lines))==8
    for row,label in zip(rows[-4:-1],['analytic bound passed','absolute neural bound',
                                     'centered neural bound'],strict=True):
        assert f'{label} in {row.split()[-1]} of 8' in text
    assert rows[-1]=='switches 2 1/2-normal 1/2-roughness'
    assert 'only changes in that decision were at d = 1/2' in text
    centered = entries['centered','1/2','roughness']
    assert F(57,100)<F(centered[4])<F(66,100)
    assert '**0.57 without consulting any weights**' in text


def control():
    def rough(x,c):
        return F(9,100)+x*(F(42,100)+F(16,100)*c)
    for d in (F(0),F(1,1024),F(1,64),F(1,8),F(1,2),F(1)):
        ceiling = F(48,100)+F(18,100)*d
        # Both orders of the difference are linear at any fixed clamp endpoints.
        # Check vertices of 0 <= l <= h <= 1, l >= (1-d)h.
        corners = [(0,0),(1,1),(1,1-d)]
        values = [abs(rough(h,p)-rough(l,q)) for h,l in corners
                  for p,q in product((F(-3,2),F(3,2)),repeat=2)]
        assert max(values)==ceiling


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    rows = (HERE/'response.txt').read_text().splitlines()
    text = (HERE/'ResponseResults.md').read_text()
    table(rows,text)
    control()
    for phrase in ['0.483478','0.063144','6 of 8','0.57 without','only changes']:
        try:
            table(rows,text.replace(phrase,'?'))
        except AssertionError:
            continue
        raise AssertionError('unchecked text alteration')
    print('Eight summary rows, decisions, separate range check and five rejected edits verified')
