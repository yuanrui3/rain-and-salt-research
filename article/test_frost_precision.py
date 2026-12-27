"""Check counts, labels, geometry and the retained numerical failure."""
from pathlib import Path
from xml.etree import ElementTree as ET
from frost_precision import counts, render

here = Path(__file__).resolve().parent
data = counts(here.parent / 'penalties')
assert [r[1] for r in data] == [84, 71, 74, 55, 54, 42, 29, 18, 9]
assert [r[2] for r in data] == [0, 3, 4, 8, 6, 3, 0, 0, 0]
svg = render(data)
assert svg == (here / 'frost_precision.svg').read_text()
root = ET.fromstring(svg)
bars = root.findall('.//{*}rect')[1:]
assert len(bars) == 18
for i, bar in enumerate(bars):
    panel, k = divmod(i, 9)
    h = float(bar.get('height'))
    assert float(bar.get('y')) + h == [232, 408][panel]
    assert h == data[k][1 + panel] * [1.5, 13][panel]
labels = [t.text for t in root.findall('.//{*}text') if t.text.isdigit()]
assert labels == [str(x) for p in (1, 2) for row in data for x in (row[p], row[0])]
assert 'one interval missed zero' in svg
paper = (here / 'ShortPaper.md').read_text()
assert paper.count('(frost_precision.svg)') == 1 and 'FrostGapAudit.md' in paper
print('PASS  nine frost grids, 24 unresolved comparisons, numerical exception retained')
