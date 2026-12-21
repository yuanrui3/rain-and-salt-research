"""Recompute the cross-tabulation and inspect the complete plotted data."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def check(lines,svg,report,paper):
    vals = defaultdict(dict)
    digests = defaultdict(set)
    for line in lines[1:]:
        i,key,channel,lo,hi,gap,_ = line.split()
        i = int(i)
        assert channel not in vals[i]
        d = D(hi)-D(lo)
        assert abs(d-D(gap)) < D('1e-17') and abs(d)>D('1e-9')
        vals[i][channel] = d
        digests[i].add(key)
    assert set(vals)==set(range(33)) and len(lines)==166
    assert all(len(v)==1 for v in digests.values())
    assert len(set.union(*digests.values()))==33
    table = Counter()
    counts = Counter()
    for i,row in vals.items():
        assert row['ice'] < 0
        a,b = [(row[t+'_rough']>0,row[t+'_normal']>0) for t in ('continuous','byte')]
        assert b[0]==b[1]
        if i==0:
            assert a==b==(True,True)
            continue
        table[a,b[0]]+=1
        counts[sum(x!=y for x,y in zip(a,b))]+=1
    assert counts=={0:19,1:2,2:11}
    assert sum(table.values())==32
    for key,label in [((False,False),'Both fell'),((False,True),'Roughness fell and normal drift rose'),
                      ((True,True),'Both rose')]:
        assert f'| {label} | {table[key,False]} | {table[key,True]} |' in report
    assert table[(True,True),False]==8 and table[(False,False),True]==3
    assert '11 of 32 alternative splits' in paper
    assert 'Eight went from greater drift to less drift in both channels, and three went the other way' in paper
    assert 'retrospective pairing' in report and 'Split 0' in report
    # Derive each reversal set without reading any sign flags.
    for channel,ids in [('rough',{5,6,8,15,19,20,21,22,23,28,29,31}),
                        ('normal',{5,6,14,15,19,20,21,22,23,28,29,31})]:
        assert {i for i,row in vals.items() if row['continuous_'+channel]*row['byte_'+channel]<0}==ids
    root = ET.fromstring(svg)
    ns = '{http://www.w3.org/2000/svg}'
    bars = {e.get('id'):e for e in root.findall(ns+'rect') if e.get('id')}
    assert len(bars)==165
    labels = {int(e.text):D(e.get('x')) for e in root.findall(ns+'text') if e.get('y')=='169'
              and e.text.isdigit()}
    assert set(labels)==set(range(33))
    layout = sorted(labels, key=labels.get)
    assert layout[0]==0
    for ids in (layout[1:20],layout[20:22],layout[22:]):
        assert ids==sorted(ids,key=lambda i:vals[i]['byte_rough'])
    assert set(layout[20:22])=={8,14}
    assert set(layout[22:])=={5,6,15,19,20,21,22,23,28,29,31}
    for j,(channel,limit) in enumerate([('ice',150),('byte_rough',200),('byte_normal',30),
                                         ('continuous_rough',40),('continuous_normal',7)]):
        for i,row in vals.items():
            bar = bars[f'b{i}_{j}']
            delta = row[channel]*10**6
            assert D(bar.get('x'))+7==labels[i]
            assert bar.get('fill')==('#006859' if delta<0 else '#ac4621')
            size = abs(delta)*36/limit
            top = D(221+91*j)-(size if delta>0 else 0)
            assert abs(D(bar.get('height'))-size)<=D('0.00000051')
            assert abs(D(bar.get('y'))-top)<=D('0.00000051')


if __name__ == '__main__':
    source = HERE.parent/'PAPER.md'
    if not source.exists():
        source = HERE.parent/'Manuscript.md'
    docs = [(HERE/'precision.svg').read_text(),(HERE/'Precision.md').read_text(),source.read_text()]
    lines = (HERE/'scores.txt').read_text().splitlines()
    check(lines,*docs)
    for idx,old,new in [(0,'#006859','#ac4621'),(0,'id="b0_0"','id="extra"'),
                        (1,'| 5 | 3 |','| 4 | 4 |'),(1,'| 8 | 14 |','| 7 | 15 |'),
                        (2,'11 of 32 alternative splits','13 of 32 alternative splits')]:
        bad = docs.copy()
        assert old in bad[idx]
        bad[idx] = bad[idx].replace(old,new)
        try:
            check(lines,*bad)
        except (AssertionError,KeyError):
            continue
        raise AssertionError(old)
    print('PASS 165 bars, pairing, six counts and five rejected edits')
