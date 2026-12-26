"""Check the arithmetic and scope of the reported continuous-clock guarantees."""
from decimal import Decimal as D
from pathlib import Path
import re


def check(text,budget=45247):
    blocks = re.findall(r'(?m)(?:^\|.*\|\n)+',text)
    counts,limits,peaks = [[[x.strip() for x in r[1:-1].split('|')]
                            for r in block.splitlines()[2:]] for block in blocks]
    names = ['-2','-3','-4','All']
    assert [r[0] for r in counts]==names
    sizes = {}
    for name,status,n,size in counts:
        if status=='fits':
            k = int(n.replace(',',''))
            assert 0<k<=budget and int(size.replace(',',''))==4*(k-1)
            sizes[name]=k
        elif status=='over budget':
            assert n==f'> {budget:,}' and size=='—'
        else:
            assert status=='blocked cell' and n=='Impossible' and size=='—'
    if 'All' in sizes:
        assert len(sizes)==4 and sizes['All']==max(sizes.values())
        assert 'attains these pooled radii' in text
    else:
        assert 'remains unresolved' in text and 'attains these pooled radii' not in text
    keys = set()
    for name,kind,m,j,x,y,t in limits:
        assert name in names and m in names[:3] and name in (m,'All')
        assert kind in ('First limit','Blocked cell') and (name,kind) not in keys
        keys.add((name,kind))
        assert 0<=int(x)<int(y)<=2**32-1 and 0<D(t)<=7200 and int(j)>=0
        if kind=='First limit':
            assert int(x)==0
        else:
            assert int(y)==int(x)+1
    for name,status,n,size in counts:
        assert ((name,'Blocked cell') in keys)==(status=='blocked cell')
        assert ((name,'First limit') in keys)==(sizes.get(name)!=1)
    assert len(peaks)==8
    for c,label in enumerate(('Normal chord','Roughness')):
        rows = peaks[c*4:c*4+4]
        assert [r[1] for r in rows[:3]]==names[:3]
        for channel,temp,v,age,site,a,b in rows:
            assert channel==label and 0<=D(v)<=2-c and 0<D(age)<=7200
            assert 0<=int(site)<16 and a!=b
            for pair in (a,b):
                assert re.fullmatch(r'\(\d+,\d+\)',pair)
                assert max(map(int,pair[1:-1].split(',')))<=255
        allrow = rows[-1]
        assert D(allrow[2])==max(D(r[2]) for r in rows[:3])
        assert any(allrow[1]==f'All (−{r[1][1:]})' and r[2:]==allrow[2:] for r in rows[:3])


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS continuous clock counts, limiting cases, channel maxima and scope')
