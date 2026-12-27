"""Verify figure geometry against exact crossings and the full-circle check."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET
import sky_figure as fig
import sky_circle as circle

here = Path(__file__).resolve().parent
rows = fig.intervals((here/'TransferSky.md').read_text())
svg = fig.render(rows)
assert (here/'sky_figure.svg').read_text()==svg
root = ET.fromstring(svg)
dots = root.findall('.//{*}circle')
assert len(dots)==8
labels = [node.text for node in root.findall('.//{*}text')]
assert any(p.get('d')=='M415 127V340' for p in root.findall('.//{*}path'))
selected = [case for case in circle.sky.cases() if case[:2]==('continuous','transfer')]
for i,((tag,left,right),case) in enumerate(zip(rows,selected,strict=True)):
    assert tag==case[2]
    for j,curve in enumerate(reversed(case[3])):
        (a,b), = circle.sky.brackets(curve)
        point = dots[2*i+j]
        assert int(point.get('cy'))==158+52*i
        pos = (F(point.get('cx'))-165)/5000
        assert max(abs(pos-a),abs(pos-b))<F(1,10**9)
        for bound in (a,b):
            assert f'{float(bound)*100:.2f}%' in labels
mat, = [m for mode,kind,m,_,_ in circle.matrices() if (mode,kind)==('continuous','transfer')]
for j,sign in enumerate(('H','L')):
    assert {r[3] for r in circle.summary(mat,j)[2]}=={sign}
paper = (here.parent/'article/ShortPaper.md').read_text()
assert paper.count('(../penalties/sky_figure.svg)')==1
assert '(../penalties/SkyCircle.md)' in paper and '(../penalties/TransferSky.md)' in paper
print('PASS eight tie points and full-circle agreement with caption')
