"""Check position, signs and rounded values directly against the score lines."""
from decimal import Decimal as D
from xml.etree.ElementTree import fromstring
from block_figure import draw
from block_table import parse


def check(lines,svg):
    chart = fromstring(svg)
    boxes = [b for b in chart.findall('.//{*}rect') if b.get('height')=='46']
    cells = [t for t in chart.findall('.//{*}text') if t.get('font-size')=='13']
    assert len(boxes)==len(cells)==64
    scores = {}
    keys = [('0','plane'),('0','outside'),('5','plane'),('5','outside')]
    for line in lines:
        row = line.split()
        if row[:3]==['light','8','analytic']:
            method,x,y,w,g = row[3:8]
            scores[method,int(x),int(y),keys.index((w,g))] = D(row[-1])
    places = set()
    for b,t in zip(boxes,cells,strict=True):
        assert int(b.get('x'))+29==int(t.get('x')) and int(b.get('y'))+28==int(t.get('y'))
        panel,u = divmod(int(b.get('x'))-47,268)
        v = int(b.get('y'))-192
        assert u%59==v%48==0
        x,y = u//59,v//48
        places.add((x,y,panel))
        assert (b.get('stroke')!='none')==(x==y==0)
        d = scores['Linear',x,y,panel]-scores['Chart',x,y,panel]
        if abs(d)<=D('1e-12'):
            assert t.text=='tie'
        else:
            assert t.text.startswith('−' if d<0 else '+')
            assert b.get('fill')==('#00645c' if d<0 else '#a0390a')
            assert abs(D(t.text.replace('−','-'))-1000*d)<=D('.0005')
    assert len(places)==64


if __name__=='__main__':
    from test_block_table import fixture
    lines = list(fixture())
    cases = [('8','analytic')]
    for variant in (lines,[s.replace('0.15','0.1').replace(' fail win win loss win',' fail win win tie win') for s in lines]):
        plot = draw(parse(variant,cases))
        check(variant,plot)
    print('PASS constructed layout controls')
