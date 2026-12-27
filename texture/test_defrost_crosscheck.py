"""Check signed 75-degree lamps from five other directions without recomputing any fields."""
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
from pathlib import Path
from xml.etree import ElementTree as ET
from light_positions import render

labels=['Z']+[f'{j}{a}' for j in (45,75) for a in ('+X','+Y','-X','-Y')]


def extrapolate(z,p,m):
    # Change error projected on high opposing directions gives both
    # horizontal energy and its cross term with the vertical component.
    hor=p+m-z
    cross=(p-m)/2
    assert hor>=D('-1e-12') and z>=0
    assert cross*cross<=hor*z+D('1e-24')
    root=D(3).sqrt()
    return (2+root)*hor/4+(2-root)*z/4+cross/2


def test():
    with localcontext() as ctx:
        ctx.prec=54
        for x in map(D,['0','-1','1','.17','-.83']):
            for z in map(D,['0','1','-.4']):
                expected=(x*(D(6).sqrt()+D(2).sqrt())/4+z*(D(6).sqrt()-D(2).sqrt())/4)**2
                actual=extrapolate(z*z,(x+z)**2/2,(z-x)**2/2)
                assert abs(actual-expected)<D('1e-50')
        try:
            extrapolate(D('1'),D('4'),D('0.01'))
        except AssertionError:
            return
        raise AssertionError('failed to reject invalid covariance')


def audit():
    score=Path(__file__).with_name('defrost_light.txt')
    report=score.with_name('DefrostLightResults.md')
    md=report.read_text()
    grid=defaultdict(dict)
    totals=[0]*6
    for line in score.read_text().splitlines()[1:]:
        x,y,l,*row=line.split()
        assert l not in grid[x,y] and len(row)==10
        grid[x,y][l]=tuple(map(D,row[:4]))
        for j,v in enumerate(row[4:]):
            totals[j]+=int(v)
    assert set(grid)=={(str(i),str(j)) for i in range(4) for j in range(4)}
    for counts in [totals[:3],totals[3:]]:
        assert ', '.join(map(str,counts)) in md
    diffs={}
    residual=[]
    for key,lamps in grid.items():
        assert set(lamps)==set(labels)
        for j in (2,3):
            for axis in 'XY':
                for sign,other in [('+','-'),('-','+')]:
                    got=extrapolate(lamps['Z'][j],lamps['45'+sign+axis][j],lamps['45'+other+axis][j])
                    residual.append(abs(got-lamps['75'+sign+axis][j]))
        for l,(a,b,c,d) in lamps.items():
            diffs[key,l]=(b-a,d-c)
    assert len(residual)==128 and max(residual)<D('1e-12')
    def category(d):
        return int(d>D('1e-12'))-int(d<D('-1e-12'))
    for l in labels:
        total=[]
        for path in [0,1]:
            counts=Counter(category(diffs[k,l][path]) for k in grid)
            total.extend([counts[-1],counts[0],counts[1]])
        assert '| '+l+' | '+' | '.join(map(str,total))+' |' in md
    peak=max(d[0] for d in diffs.values())
    locations=[(k,l) for (k,l),v in diffs.items() if v[0]==peak]
    for (x,y),l in locations:
        assert f'{l} ({x}, {y})' in md
    # Retrospective position display. Verify each cell, including orientation.
    svg=score.with_name('light_positions.svg').read_text()
    assert svg==render()
    doc=ET.fromstring(svg)
    rects=doc.findall('{*}rect')[1:]
    assert len(rects)==144
    plus={(int(t.attrib['x']),int(t.attrib['y'])) for t in doc.findall('{*}text') if t.text=='+'}
    assert len(plus)==16
    seen=set()
    for r in rects:
        left,top=(int(r.attrib[k]) for k in ('x','y'))
        y,dx=divmod(left-156,160)
        x,e=divmod(dx,36)
        assert e==0
        index=[130,170,203,236,269,309,342,375,408].index(top)
        key=((str(x),str(y)),labels[index])
        assert key not in seen
        seen.add(key)
        a,b=diffs[key]
        assert a==b and category(a)!=0
        assert r.attrib['fill']==('#a73d1f' if a>0 else '#b3deda')
        assert ((left+16,top+20) in plus)==(a>0)
    assert not any(totals)
    assert sum(diffs[k,'Z'][0]>0 for k in grid)==11
    angled=[(k,l) for (k,l),(a,b) in diffs.items() if l!='Z' and a>0]
    assert Counter(k for k,l in angled)=={('1','3'):4,('3','3'):1}
    assert locations==[(('1','3'),'75+Y')]
    print('cross-check from Z and four 45-degree responses',len(residual),'largest residual',max(residual))
    print('max',peak,locations,'counts',totals)
    print('clamped x signed',Counter(tuple(map(category,d)) for d in diffs.values()))


if __name__=='__main__':
    test()
    with localcontext() as ctx:
        ctx.prec=50
        audit()
