"""Independent checks on plotted segment geometry, signs and primary decision."""
from fractions import Fraction as F
from xml.etree import ElementTree as ET
from width_report import HERE,report,parse,baseline
from width_figure import draw


def verify(lines,prior,svg,text):
    rows = parse(lines,prior)
    assert svg==draw(rows) and text==report(rows)
    assert len([s for s in text.splitlines() if s.startswith('|')])==8
    plots = {e.get('id'):e for e in ET.fromstring(svg).iter() if e.get('id')}
    assert len(plots)==96
    primary = []
    for s in lines:
        m,x,y,g,*rest = s.split()
        key = f'{m}-{g}-{x}{y}'
        plot = plots.pop(key)
        boxes = [node for node in plot if node.tag.endswith('}rect')]
        marks = [node for node in plot if node.tag.endswith('}path')]
        roots = rest[-2].split(',') if rest[-2]!='-' else []
        assert len(marks)==len(roots)
        offset = {'analytic':82,'table':452,'neural':822}[m]
        top = {'plane':156,'outside':473}[g]+15*(4*int(x)+int(y))
        poly = [F(x) for x in rest[-1].split(',')]
        left = offset
        for node in boxes:
            assert int(node.get('y'))==top
            a,w = float(node.get('x')),float(node.get('width'))
            assert abs(a-left)<2e-7
            left = a+w
            # Strict interior sample away from the displayed bracket midpoint.
            if w>1e-4:
                t = F((a+w/2-offset)/290)
                gap = sum(c*t**i for i,c in enumerate(poly))
                color = '#007265' if gap<0 else '#c15a2d' if gap>0 else '#aebbbd'
                assert node.get('fill')==color
        assert abs(left-offset-290)<2e-7
        for path,raw in zip(marks,roots,strict=True):
            a,b,_ = map(F,raw.split(':'))
            pos = float(path.get('d').split()[0][1:])
            assert abs(pos-offset-145*float(a+b))<1e-7
        if m=='analytic' and x==y=='0':
            primary.append(rest[4]=='1')
    assert len(primary)==2 and ('WidthPlan.md) passed.' in text)==all(primary)
    assert not plots


if __name__=='__main__':
    prior = baseline((HERE/'refine.txt').read_text().splitlines())[1]
    verify((HERE/'width.txt').read_text().splitlines(),prior,(HERE/'width.svg').read_text(),
           (HERE/'WidthResults.md').read_text())
