"""Check site coordinates, unscaled distances, figure and quantitative claims."""
from collections import Counter
from math import hypot,dist,sqrt
from xml.etree import ElementTree as ET
import numpy as np
from pole_table import HERE,parse,table
from pole_figure import draw,read
from pole_verify import history,bit,K


def check_sites(sites):
    from trace import inputs
    src = {t:n for t,m,n in inputs() if m=='analytic'}
    a,b = [history([src[t][j] for t in (2,3,8,14)],'Commit')[2][2] for j in (0,1)]
    for i,x,y,flags,e,f,d,g in sites:
        assert (x,y)==(i//13-8,i%13-6)
        u,v = src[8][:,i]
        assert flags==bit(u)+2*bit(v)
        def scores(s,t):
            return hypot(dist(u,s),dist(v,t))/sqrt(2),dist(t-s,v-u)
        p,q = scores(a[i],b[i])
        r,s = scores(np.array(K) if bit(u) else a[i],np.array(K) if bit(v) else b[i])
        np.testing.assert_allclose((e,f,d,g),(p,r,q,s),atol=2e-14,rtol=0)
    assert Counter(row[3] for row in sites)=={0:119,1:30,3:72}
    single = [row for row in sites if row[3]==1]
    assert all(e-f>1e-12 for *_,e,f,d,g in single)
    assert sum(g-d>1e-12 for *_,d,g in single)==14
    assert sum(d-g>1e-12 for *_,d,g in single)==16
    assert next(i for i,*_,d,g in single if g>d)==70


def check(text,paper,sites,cells,parts):
    assert [s for s in text.splitlines() if s.startswith('|')]==list(table(cells))
    key = 'analytic','Commit','Early',8
    a,b,c,d,n,r,first = cells[key]
    assert (n,r,first)==(30,14,70)
    assert parts[(*key,'both')][:5]==(72,72,0,0,0)
    assert parts[(*key,'omission')][:5]==(30,16,0,14,14)
    assert parts[(*key,'neither')][:5]==(119,0,119,0,0)
    assert parts[(*key,'stamp')][0]==0
    for percentage in (100*(1-d/c),100*parts[(*key,'both')][-1]/(d*d-c*c)):
        token = f'{percentage:.2f}%'
        assert token in text and token in paper
    for row in (sites[first][4:],(a,b,c,d)):
        for i in (0,2):
            assert f'from {row[i]:.5g} to {row[i+1]:.5g}' in text
    for token in ('14 of the 30 sites','**70** at (−3, −1)','72 sites with both flags',
                  '119 sites with neither flag','956 to 1,068','718 to 830','48 streams'):
        assert token in text
    assert 'all 30 sites' in paper and '14 of them' in paper and '112 bytes' in paper
    for t in (2,3,7,8,14):
        rows = [vals for k,vals in cells.items() if k[-1]==t]
        if t==2:
            assert all(row[2]==row[3]==0 for row in rows)
        elif t==14:
            assert sum(row[2]==0 for row in rows)==12 and all(row[3]==0 for row in rows)
        else:
            assert all(row[2]-row[3]>1e-12 for row in rows)
            if t!=8:
                values = [row[5] for row in rows]
                assert f'{min(values)} to {max(values)}' in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sites = list(read((HERE/'pole_sites.txt').read_text().splitlines()))
    check_sites(sites)
    image = (HERE/'pole_sites.svg').read_text()
    assert image==draw(sites)+'\n'
    assert len(ET.fromstring(image).findall('.//{*}circle'))==30
    cells,parts = parse((HERE/'pole.txt').read_text().splitlines())
    text = (HERE/'PoleResults.md').read_text()
    path = HERE.parent/'PAPER.md'
    if not path.exists():
        path = HERE.parent/'Manuscript.md'
    paper, = [line for line in path.read_text().splitlines() if '(hodge/PoleResults.md)' in line]
    check(text,paper,sites,cells,parts)
    for token in ('19.70%','97.81%','0.0016438','0.0012393','13/30','14 of the 30',
                  '−3, −1','718 to 830','9 to 17'):
        try:
            check(text.replace(token,'?'),paper,sites,cells,parts)
        except AssertionError:
            continue
        raise AssertionError('undetected edit to '+token)
    print('PASS 221 sites, figure, manuscript, table and nine rejected edits')
