"""Reconcile the article's stage comparisons and the two plotted laws."""
from decimal import Decimal as D
from pathlib import Path
import xml.etree.ElementTree as ET

from hinge_figure import diagram,examples

HERE = Path(__file__).resolve().parent


def check(text,svg,stages,records):
    def rise(channel):
        [(a,b)] = [(D(x),D(y)) for tag,group,k,x,y,*_ in stages
                   if tag=='rms' and group=='all' and k==channel]
        return 100*(b/a-1)
    raw,packed = rise('continuous_input'),rise('byte_input')
    masked,rounded = rise('continuous_gated'),rise('byte_gated')
    assert rise('ice')<0<rise('rime') and 0<raw<masked<rounded<packed
    for k in ('continuous','byte'):
        assert abs(rise(k+'_base')-rise(k+'_gated'))<D('1e-8')
    assert f'continuous frost (from {raw:.2f}% to {masked:.2f}%)' in text
    assert f'eight-bit frost (from {packed:.2f}% to {rounded:.2f}%)' in text
    assert 'For the fitted neural material with reference coverage' in text
    assert 'reversed which fit was steadier on all 164 pairs taken together' in text
    assert 'smoothing both bends' in text and '(spill/hinge.svg)' in text
    pairs = examples(records)
    root = ET.fromstring(svg)
    labels = [e.text for e in root.findall('{*}text')]
    bars = root.findall('{*}rect')[1:]
    assert len(bars)==4 and len(root.findall('{*}polyline'))==2
    for i,(t,a,b,x,y,d) in enumerate(pairs):
        assert labels.count(f'Bend at {t:.3f}')==2
        assert (y>x)==(i==0)
        for j,num in enumerate((x,y)):
            assert labels.count(f'{num:.2f}')==1
            assert abs(float(bars[2*i+j].get('width'))/.58-num)<.001
    assert svg.strip()==diagram(records)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE.parent/'PAPER.md').read_text()
    svg = (HERE/'hinge.svg').read_text()
    stages = [s.split() for s in (HERE.parent/'penalties'/'stages.txt').read_text().splitlines()]
    records = (HERE/'hinge.txt').read_text().splitlines()
    check(text,svg,stages,records)
    for token in ('2.94%','17.11%','0.82%','21.58%','fitted neural material',
                  'smoothing both bends','229.99','483.20','Bend at 0.401'):
        try:
            check(text.replace(token,'?'),svg.replace(token,'?'),stages,records)
        except AssertionError:
            continue
        raise AssertionError('unchecked '+token)
    print('Stage percentages, material scope, figure values and nine mutations checked')
