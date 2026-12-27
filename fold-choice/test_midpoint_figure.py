"""Read both fitted error ranges and the reference marker directly from the SVG."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re
from midpoint_figure import render


def audit(root):
    content=(root/'midpoint.svg').read_text()
    assert render()+'\n'==content
    doc=ET.fromstring(content)
    marks={node.get('id'):node.get('d') for node in doc.iter() if node.tag.endswith('}path') and node.get('id')}
    assert set(marks)=={'coarse','range0','range1','range2','range3'}
    rows=(root/'midpoint.txt').read_text().splitlines()
    table=[dict(zip(rows[1].split(),line.split(),strict=True)) for line in rows[3:67]]
    assert len(table)==64 and all(int(row['seed'])!=18023 for row in table)
    labels=[node.text for node in doc.iter() if node.tag.endswith('}text')]
    def units(x):
        return (float(x)-238)/338
    base=float(rows[0].split()[-1])*1000
    assert abs(units(marks['coarse'][1:].split()[0])-base)<1e-10
    assert f'Coarse solver  {base:.3f}' in labels
    for i,key in enumerate(['mae0','m0','mae1','m1']):
        low,high=re.fullmatch(r'M([.0-9]+) [0-9]+ H([.0-9]+)',marks[f'range{i}']).groups()
        arr=[float(r[key])*1000 for r in table]
        for coord,value in [(low,min(arr)),(high,max(arr))]:
            assert abs(units(coord)-value)<1e-10 and f'{value:.3f}' in labels
        assert min(arr)>base


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
