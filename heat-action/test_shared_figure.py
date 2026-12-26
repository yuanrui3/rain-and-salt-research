"""Check plotted geometry and the entire equality table independently."""
from pathlib import Path
from xml.etree import ElementTree as ET
from fractions import Fraction as Q
from shared_figure import draw
from shared_errors import section

here = Path(__file__).resolve().parent
doc = (here/'SharedErrors.md').read_text()
svg = (here/'shared_errors.svg').read_text()
assert draw()==svg and '(shared_errors.svg)' in doc
target = {'0012':({(0,0),(8,4)},2,2),'0102':({(0,0),(8,2),(0,4)},1,3),
          '0112':({(0,0),(16,4),(0,2)},1,Q(5,2))}


def verify(text):
    root = ET.fromstring(text)
    for j,(key,(pairs,a,b)) in enumerate(target.items()):
        area, = root.findall(f".//*[@id='area-{key}']")
        line, = root.findall(f".//*[@id='slice-{key}']")
        x0 = 62+390*j
        points = [p.split(',') for p in area.attrib['points'].split()]
        assert {(Q(int(x)-x0,19),Q(421-int(y),48)) for x,y in points}==pairs
        for index,y in enumerate((a,b),1):
            assert int(line.attrib[f'x{index}'])==x0+76
            assert int(line.attrib[f'y{index}'])==421-48*y
    assert 'A / E = 2<' in text and 'A / E = 1 to 3<' in text and 'A / E = 1 to 2.5<' in text


verify(svg)
for old,new in [('138','139'),('4,229','4,230'),('1 to 3<','1 to 4<')]:
    broken = svg.replace(old,new)
    assert broken!=svg
    try:
        verify(broken)
    except AssertionError:
        continue
    raise AssertionError('Damaged geometry accepted')

rows = [s for s in doc.splitlines() if s.startswith('|')][2:]
seen = set()
for row in rows:
    keys,maximum,left,right = (v.strip() for v in row.split('|')[1:-1])
    for key in keys.split(', '):
        assert key not in seen
        seen.add(key)
        E = Q(1,100)
        top = {'0':Q(0),'8E':8*E,'16E/3':16*E/3,'16E':16*E}[maximum]
        for I in (0*E,top/3,top):
            formulas = {'0':0,'I/4':I/4,'I/2':I/2,'4E':4*E,'4E − I/4':4*E-I/4,'2E + I/8':2*E+I/8}
            assert tuple(z[0] for z in section(key,E,I))==(formulas[left],formulas[right])
        try:
            section(key,E,top+Q(1,10000))
        except ValueError:
            continue
        raise AssertionError('Advertised maximum too small')
assert len(seen)==15
print('PASS all 15 table entries, three plotted slices and three damaged figures')
