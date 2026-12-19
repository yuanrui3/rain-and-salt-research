"""Check the rounded report independently, then plot relative changes."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from xml.sax.saxutils import escape

eps = D('1e-12')
rounding = D('2.01e-14')
cells, ranks = {}, {}
for line in Path(__file__).with_name('results.txt').read_text().splitlines()[2:]:
    kind, step, arm, channel, *rest = line.split()
    key = (step,arm,channel)
    if kind == 'cell':
        model = rest[0]
        ms,mr,mt,s,r,t,cross,delta = map(D,rest[1:9])
        assert s > 0 and ms > 0 and r >= 0 and t >= 0
        assert abs(t-s-r-cross) <= rounding and abs(delta-(t-s)) <= rounding
        assert abs(cross) > eps and abs(delta) > eps
        assert rest[9:11] == [str(cross < -eps), str(delta < -eps)]
        counts = list(map(int,rest[11:]))
        assert len(counts) == 3 and min(counts) >= 0 and sum(counts) == 512
        assert (*key,model) not in cells
        cells[(*key,model)] = (r,t,100*(t-s)/s,100*(mt-ms)/ms,counts[0])
    elif kind == 'rank':
        assert key not in ranks
        ranks[key] = rest
    else:
        assert kind == 'PASS'

arms = ('WeatherFlag','Combined')
models = ('table','neural')
keys = set(product(('2','10'),arms,('normal','roughness')))
assert set(ranks) == keys and len(cells) == 16
for key in keys:
    a,b = (cells[(*key,model)] for model in models)
    winners = ['tie' if abs(x-y) <= eps else 'table' if x < y else 'neural'
               for x,y in zip(a[:2],b[:2])]
    assert ranks[key] == [*winners,str(winners[0] != winners[1])]
normal = [v for k,v in cells.items() if k[2] == 'normal']
assert len(normal) == 8 and sum(v[2]<0 for v in normal) == 6
assert all(v[3]>0 for v in normal) and sum(v[4]>256 for v in normal) == 2

print('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="546" viewBox="0 0 1080 546">')
print('<title>Changes in error of the shading normal interaction on 512 simulated nights</title>')
print('<desc>Six of eight squared errors decrease, but all eight mean distances increase.</desc>')
print('<rect width="1080" height="546" fill="#f5f8f6" rx="12"/>')
print('<g font-family="Arial, sans-serif" fill="#173b40">')


def label(x,y,words,size=18,bold=False,anchor='start'):
    weight = 'bold' if bold else 'normal'
    print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
          f'font-weight="{weight}">{escape(words)}</text>')


label(30,40,'Mean squared error can fall while mean distance grows',26,True)
label(30,72,'Shading normals relative to analytic shading with the same forecast · 512 synthetic nights',18)
for x, name in [(30,'Replay'),(130,'Arrival frost'),(282,'Material'),(404,'Mean squared distance'),(739,'Mean distance')]:
    label(x,119,name,18,True)
for x in (540,803):
    print(f'<path d="M{x} 137v310" stroke="#768e91" stroke-width="1.5"/>')
for i,(step,arm,model) in enumerate(product(('2','10'),arms,models)):
    y = 160+i*37+(i//2)*8
    if i%4 == 0:
        label(30,y,step+' s',19,True)
    if i%2 == 0:
        label(130,y,'Omitted' if arm == 'WeatherFlag' else 'Four bits')
    label(282,y,model.capitalize())
    _,_,squared,linear,_ = cells[step,arm,'normal',model]
    for origin,scale,value,right in [(540,294,squared,696),(803,96,linear,1046)]:
        width = float(abs(value))*scale
        assert 0 < width < 145
        left = origin-width if value < 0 else origin
        color = '#13746a' if value < 0 else '#b3511d'
        print(f'<rect x="{left:.2f}" y="{y-14}" width="{width:.2f}" height="16" fill="{color}"/>')
        label(right,y,f'{value:+.3f}%',17,True,'end')
label(30,485,'Left of zero means lower error. Each panel uses its own scale. Both forecasts include weather and order.',17)
label(30,515,'Distances compare changes in action response under opposite weather histories at fixed surface points.',17)
print('</g></svg>')
