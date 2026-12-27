"""Trace the two observation rules to distinct tests and reconstruct the graphic."""
from pathlib import Path
from xml.etree.ElementTree import fromstring
from decimal import Decimal
from reading import draw


def check(root):
    def read(name):
        return (root/name).read_text()
    def row(name,key):
        match,=[s for s in read(name).splitlines() if s.startswith('| '+key+' |')]
        return [v.strip() for v in match.split('|')[1:-1]]
    guide=read('article/Readings.md')
    paper=read('PAPER.md')
    short=read('article/ShortPaper.md')
    evidence=read('article/Evidence.md')
    source=read('contact/ChangingLoss.md')
    svg=read('article/reading.svg')
    assert draw(source)==svg
    assert '| 100 | 32 | 0 −1 −2 | 4 0 0 | −15 and 7 |' in source
    assert '| All | 0 | 0 | 9 | 111 |' in source
    assert '34 panels of eight sites' in read('contact/PanelTransfer.md')
    assert row('contact/ContinuationLoss.md','100')[1:]==['2','1','-4 to 0','4']
    tree=fromstring(svg)
    tags=list(tree)
    def tag(node):
        return node.tag.split('}')[-1]
    assert all(tag(t) in ('title','desc','rect','text','path') for t in tags)
    # Extract the rendered symbols and crosses independently of the generator.
    for side,losses in enumerate(((4,4,4),(4,0,0))):
        visible=0
        for t,offset in enumerate(('0','−1','−2')):
            _,x,y,_=row('contact/ChangingLoss.md',offset)
            for j,(site,p,q) in enumerate(zip((0,1,4,7,11,13),x.split(),y.split())):
                xpos=154+555*side+72*j
                ypos=213+56*t
                i,=[i for i,v in enumerate(tags) if tag(v)=='text' and
                    v.get('x')==str(xpos) and v.get('y')==str(ypos)]
                assert tags[i].text==('≠' if p!=q else '=')
                lost=tag(tags[i-1])=='path'
                assert lost==(site==losses[t])
                visible+=int(not lost and p!=q)
        assert visible==(2,0)[side]
    assert row('penalties/JointSites.md','100 | 7')[-1]=='102'
    assert row('penalties/PoolSites.md','7')[1:]==['102','102','100','2']
    name,full,_,reading,pair=row('penalties/PoolSites.md','0 2 3 5 11 13 14')
    n=int(read('penalties/weather.txt').split()[1])
    assert len(name.split())==7 and n==164
    assert f'{full} pairs kept seven sites and {n-int(full)} kept six' in guide
    total=7*int(full)+6*(n-int(full))
    assert f'{total:,} site scores' in guide
    assert 'They may do so on different visits.' in guide
    assert Decimal(reading)<0<Decimal(pair)
    assert f'+{pair} to {reading.replace("-","−")} millionths' in guide
    assert '102 seven-site choices' in guide and 'at the same visit' in guide
    assert 'the same site missing throughout' in paper
    assert 'one fixed missing location' in evidence
    assert '24 of 164 pairs' in short and 'changing only the weights' in short
    assert all('Readings.md' in t for t in (paper,short,evidence))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check(Path(__file__).resolve().parents[1])
    print('PASS observation rules, 36 comparisons, loss patterns and pooling example')
