"""Check all illustrated codes against the original evaluator and SVG labels."""
from pathlib import Path
from xml.etree import ElementTree
import panel_figure as fig
from sparse_normals import inputs


def audit():
    _,values,_,_,_,_ = inputs()
    data = fig.readings()
    assert data.shape==(3,10,2)
    assert fig.COLS==[(i,3) for i in (0,1,2,3,4,5,13,15)]+[(0,0),(4,1)]
    root = Path(__file__).resolve().parent
    svg = (root/'panel.svg').read_text()
    assert fig.draw(data)==svg
    dom = ElementTree.fromstring(svg)
    labels = [t for t in dom.iter('{http://www.w3.org/2000/svg}text') if ' | ' in t.text]
    cells = list(dom.iter('{http://www.w3.org/2000/svg}rect'))[1:]
    assert len(labels)==len(cells)==30
    for t,z in enumerate((0,-1,-2)):
        diff = set()
        for j,(site,component) in enumerate(fig.COLS):
            readings = tuple(int(values[102,d][z+2,site,component]) for d in (-15,15))
            assert readings==tuple(data[t,j])
            mark = labels[10*t+j]
            assert mark.text.replace('−','-')==' | '.join(map(str,readings))
            assert int(mark.get('x'))==203+j*90 and int(mark.get('y'))==224+t*75
            changed = readings[0]!=readings[1]
            if changed:
                diff.add((site,component))
            colour = '#006760' if component==3 else '#a34220'
            assert cells[t*10+j].get('fill')==(colour if changed else '#e4e9e7')
        assert diff==({(0,0),(15,3)},set(),{(4,3)})[t]
    guide = (root.parent/'article/Evidence.md').read_text()
    assert guide.count('](../contact/panel.svg)')==1
    assert 'Normal x at site 0 and roughness at site 15' in guide
    assert 'This example separates one pair.' in guide
    print('PASS 60 signed observations, 30 cells and three differences')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
