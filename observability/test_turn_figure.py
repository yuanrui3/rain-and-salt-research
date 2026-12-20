"""Verify all plotted coordinates against independent vertical geometry."""
from math import cos, sin, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
import re


def verify(xml):
    root = ET.fromstring(xml)
    assert root.get('viewBox')=='0 0 1060 508' and root.get('role')=='img'
    paths = {item.get('id'):item.get('d') for item in root.iter() if item.tag.endswith('}path')}
    angle = .14*1.2*(1.38+.73*3.6/sqrt(27))
    left = paths['turn'].split()
    assert left[:6]==['M142','177','A255','255','0','0']
    assert left[6]=='1'
    for value, expected in zip(left[-2:],(142+255*sin(angle),432-255*cos(angle)),strict=True):
        assert abs(float(value)-expected)<.00051
    for key in ('relaxed','spherical'):
        pairs = re.findall(r'[ML]([0-9.]+) ([0-9.]+)',paths[key])
        assert len(pairs)==161
        for i,(x,y) in enumerate(pairs):
            t = i*angle/160
            z = 1-t if key=='relaxed' else cos(t)
            # Direct squared residuals for the proposed reference height.
            target = 2*(z-1)
            gap = (-.4-target)**2 - target**2
            assert abs(float(x)-(531+381*i/160))<.00051
            assert abs(float(y)-(253-445*gap))<.00051
    text = ' '.join(root.itertext())
    for value in ('+0.0804','−0.3469','0.950','0.683','0.900','18.15°'):
        assert value in text


if __name__ == '__main__':
    source = Path(__file__).with_name('turn.svg').read_text()
    verify(source)
    try:
        verify(source.replace('+0.0804','−0.0804'))
    except AssertionError:
        print('PASS 322 graph points, arc, endpoint labels and a sign fault')
    else:
        raise AssertionError('sign changed without detection')
