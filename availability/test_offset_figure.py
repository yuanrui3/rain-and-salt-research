"""Decode the chart using the archived scores and printed axis ticks."""
from pathlib import Path
from xml.etree import ElementTree as ET
from decimal import Decimal as D

HERE = Path(__file__).resolve().parent


def verify(svg,source,article):
    root = ET.fromstring(svg)
    texts = root.findall('.//{*}text')
    labels = [t.text for t in texts]
    assert 'Panels use different scales.' in ' '.join(labels)
    assert all(x in labels for x in ['Supplied-state target','Replay target'])
    circles = [c for c in root.findall('.//{*}circle') if float(c.get('cy'))>200]
    squares = [r for r in root.findall('.//{*}rect') if float(r.get('y','0'))>200]
    assert len(circles)==len(squares)==16
    scores = {}
    for line in source.splitlines()[2:]:
        row = line.split()
        if row[0]=='row':
            scores[tuple(row[1:5])] = tuple(D(row[i])*10**6 for i in (5,8))
    ticks = [t for t in texts if t.get('y')=='206']
    assert len(ticks)==10
    counts = [0,0,0,0]
    for j,(sq,dot) in enumerate(zip(squares,circles,strict=True)):
        panel = j%2
        pairs = ticks[5*panel:5*panel+5]
        axis = [(D(t.get('x')),D(t.text.replace('−','-'))) for t in pairs]
        slope = (axis[-1][1]-axis[0][1])/(axis[-1][0]-axis[0][0])
        def read(x):
            return axis[0][1]+(x-axis[0][0])*slope
        for x,v in axis:
            assert abs(read(x)-v)<D('1e-9')
        key = ('2' if j<8 else '10','plane' if j%8<4 else 'outside',
               'WeatherFlag' if j%4<2 else 'Combined')
        a,f = [scores[(*key,k)][panel] for k in ('A','F')]
        coords = D(sq.get('x'))+D(sq.get('width'))/2,D(dot.get('cx'))
        for k,(coord,expected) in enumerate(zip(coords,(a,f),strict=True)):
            assert abs(read(coord)-expected)<D('.001')
            counts[2*panel+k] += int(expected<0)
        assert dot.get('fill')==('#aa4022' if f<0 else '#00746c')
        assert float(dot.get('cy'))-float(sq.get('y'))-5>=13
        assert f'{f:+.1f}'.replace('-', '−') in labels
    assert counts==[0,0,4,6]
    assert 'all eight forecasts' in root.find('{*}desc').text
    assert 'availability/offset_figure.svg' in article
    assert '16 of those 24 comparisons' in article
    assert 'The 24 means reuse the same 512 synthetic nights.' in article


if __name__=='__main__':
    verify((HERE/'offset_figure.svg').read_text(),(HERE/'cross_offset.txt').read_text(),
           (HERE.parent/'PAPER.md').read_text())
    print('PASS chart scales, 32 endpoints, 16 labels, signs and manuscript')
