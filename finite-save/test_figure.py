from math import log10
from pathlib import Path
from xml.etree import ElementTree as ET
from figure import extract,draw

root = Path(__file__).resolve().parent
raw = (root/'Results.md').read_text()
graph = draw(extract(raw))
doc = ET.fromstring(graph)
ns = '{http://www.w3.org/2000/svg}'
bars = doc.findall('.//'+ns+'rect')[1:]
dots = doc.findall('.//'+ns+'circle')
assert [int(b.get('width')) for b in bars]==[216,96,72,72]
xs = [float(d.get('cx')) for d in dots]
for x,value in zip(xs,[.222156494286488,.002223137515488,.000007380605220,.0000000000188445],strict=True):
    assert abs(x-(908+37*log10(value)))<.001
assert '1.88 × 10⁻¹¹' in graph
assert graph+'\n'==(root/'rounding.svg').read_text()
for modified in (raw.replace('| Both 16','| Missing 16'),raw.replace('0.222156494286488','0.9')):
    try:
        extract(modified)
    except AssertionError:
        continue
    raise AssertionError('Invalid plot data accepted')
print('PASS bar counts, logarithmic coordinates and finite rounding figure')
