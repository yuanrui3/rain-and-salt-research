"""Read the released means independently and check the SVG and both replay tables."""
from math import pi, sin, tan, floor, isclose
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent


def check():
    # A numerical root check uses the ratio tan(x)/x rather than the
    # rational enclosure used for the published directional bound.
    a, b = .5, 1.55
    for _ in range(60):
        mid = (a+b)/2
        if tan(mid)/mid > 4:
            b = mid
        else:
            a = mid
    c = pi*sin(a)**4/(2*a)
    assert isclose(c, 1.0581944677, rel_tol=1e-10)
    records = {}
    for line in (ROOT/'results.txt').read_text().splitlines():
        p = line.split()
        if p[:1] != ['cell'] or p[3] != 'normal':
            continue
        s,r,t,s2,r2,t2 = map(float,p[5:11])
        fraction = .5 + (s-t)/(2*r)
        overlap = fraction*r/2
        v = overlap**2/min(s2, r2)
        assert t > s
        key = (p[1]+' s',p[2],p[4])
        assert key not in records
        records[key] = (overlap, fraction, floor(30000*v)/100,
                        floor(40000*v/c)/100, 100*(1-t2/s2))
    assert len(records)==8
    markdown = (ROOT/'ProjectionResults.md').read_text()
    table = [l.split('|')[1:-1] for l in markdown.splitlines() if re.match(r'^\| \d+ s ', l)]
    assert len(table)==8
    root = ET.parse(ROOT/'projected.svg').getroot()
    labels = [e.text for e in root if e.tag.endswith('}text')]
    seen = set()
    for row in table:
        key = tuple(s.strip() for s in row[:3])
        assert key not in seen
        seen.add(key)
        m,f,base,bound,_ = records[key]
        for col, value in zip(row[3:5], (m,f), strict=True):
            lo, hi = map(float,col.strip()[1:-1].split(', '))
            assert lo <= value <= hi and hi-lo < 2.01e-8
        assert [float(v.strip()[:-1]) for v in row[5:]] == [base,bound]
        if key[0]=='2 s':
            assert f'≥ {bound:.2f}%' in labels and f'{100*f:.2f}%' in labels
    _,f,_,bound,improvement = records['2 s','WeatherFlag','neural']
    assert round(100*f,2)==47.47 and bound==15.34 and round(improvement,3)==.393
    print('PASS eight projection bounds, four chart rows and the worked comparison')


if __name__ == '__main__':
    check()
