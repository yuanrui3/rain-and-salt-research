"""Trace claims and geometry in the registered-reference example."""
from math import degrees, dist, radians
from pathlib import Path
from xml.etree import ElementTree as ET

from phase import U,center,critical

HERE = Path(__file__).resolve().parent


def check(text,supp,svg):
    value = f'{degrees(critical()):.8f}'
    assert value+' degrees' in text and '4δ' in text and '164006s²' in text
    assert '0.02434446828° and 0.02434446829°' in text
    assert '0.025° permits both signs' in supp
    assert 'no corresponding bound for an actual camera' in supp
    assert dist(U,center(radians(.025)))<2
    root = ET.fromstring(svg)
    labels = [t.text for t in root.findall('{*}text')]
    assert value+'°' in labels and '0.12°' in labels
    disks = [c for c in root.findall('{*}circle') if c.get('r')=='56']
    assert len(disks)==6
    for i,delta in enumerate((0,critical(),radians(.12))):
        u,v = disks[2*i:2*i+2]
        x = float(v.get('cx'))-float(u.get('cx'))
        y = float(u.get('cy'))-float(v.get('cy'))
        a,b = center(delta)
        assert dist((x,y),(56*(a-40),56*b))<.001


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fields = [(HERE/name).read_text() for name in ('Phase.md','../SUPPLEMENT.md','phase.svg')]
    check(*fields)
    for token in ('0.02434447','164006','0.025°','0.12°','r="56"','actual camera'):
        try:
            check(*(s.replace(token,'r="55"' if token.startswith('r=') else '0') for s in fields))
        except AssertionError:
            continue
        raise AssertionError('missed mutation '+token)
    print('Disk coordinates, angle claims and six mutations checked')
