"""Verify every plotted row and both conditions from the numeric tables."""
from xml.etree import ElementTree as ET
from linkage_figure import ROOT,figure,lines

doc=(ROOT/'linkage.svg').read_text()
assert doc==figure()+'\n'
root=ET.fromstring(doc)
circles=root.findall('{*}circle')
assert len(circles)==221+2+18
ids=list(map(int,lines('linkage-swap.txt')[0][-1].split(',')))
for i,point in enumerate(circles[:221]):
    x,y=divmod(i,13)
    assert (float(point.get('cx')),float(point.get('cy')))==(40+21*x,427-21*y)
    assert (point.get('fill')=='#ab411c')==(ids[i]!=i)
scores=[r for r in lines('linkage-anchor.txt') if r[1:3]==['neural','N']]
labels=[e.text for e in root.findall('{*}text')]
for i,row in enumerate(scores):
    assert row[0]+' s' in labels
    for j in range(2):
        point=circles[223+2*i+j]
        assert point.get('fill')==circles[221+j].get('fill')
        assert int(point.get('cy'))==165+32*i+10*j
        assert abs(float(point.get('cx'))-520-1.15e6*float(row[3+j]))<0.000051
