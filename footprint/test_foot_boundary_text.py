from xml.etree.ElementTree import fromstring
from test_foot_boundary import HERE,oracle
from foot_boundary_figure import draw

def read(name):
    return (HERE/name).read_text()

def table(parts):
    return '| '+' | '.join(parts)+' |'

assert __debug__
figure=read('foot-boundary.svg')
assert draw()==figure
root=fromstring(figure)
for t in (11,12):
    panel=root.find(f".//*[@id='t{t}']")
    assert len(panel)==221
    for i,dot in enumerate(panel):
        x,y=divmod(i,13)
        p,q=[oracle(x-8,y-6,t,True,k) for k in (0,1)]
        assert p<=q
        xx,yy=(48 if t==11 else 468)+20*x,340-20*y
        if p==0 and q>0:
            assert dot.tag.endswith('}path') and dot.get('d').startswith(f'M{xx} {yy-8}l')
        else:
            assert dot.tag.endswith('}circle')
            assert (int(dot.get('cx')),int(dot.get('cy')))==(xx,yy)
            assert dot.get('r')==('2.4' if q==0 else '6' if q==p else '7')
summary=read('Boundary.md')
assert '](foot-boundary.svg)' in summary
for line in read('foot-boundary.txt').splitlines()[1:]:
    row=line.split()
    fraction='unavailable' if row[-1]=='NA' else f'{float(row[-1]):.2%}'
    assert table([row[0],*row[3:8],fraction]) in summary
doc=read('BoundaryCohort.md')
lines=[s.split() for s in read('foot-boundary-cohort.txt').splitlines()[1:]]
assert [(r[0],r[1],r[2]) for r in lines if r[-1]=='1']==[('11','12','rough')]
for row in lines:
    if row[:2]==['11','12']:
        label='Absolute roughness contrast' if row[2]=='rough' else 'Normal vector distance'
        assert table([label,*[f'{float(z):+.6f}'.replace('-','−') for z in row[4:7]],' / '.join(row[7:10])]) in doc
article=HERE.parent/'article'
paper=(article/'ShortPaper.md').read_text()
blind=(article/'WeatherJoinBlind.md').read_text()
for score in ('raw','residual'):
    output=(article/'weather-join-blind.txt').read_text()
    for row in ('zero_gate 0 distinct 16 storms 89','zero_gate 1 distinct 1 storms 75','swaps 9000',
                'main changed_links 0 first -','both changed_links 0 first -'):
        assert score+' '+row+'\n' in output
assert '75 storm pairs' in blind and 'other 89 pairs' in blind
assert '9,000 of 19,680' in blind and '9,000 undetected swaps' in paper
assert '24 decreased, 32 stayed constant and none increased' in paper
