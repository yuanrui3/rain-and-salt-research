"""Read only the two small aggregate reports. Never fit or replay weather."""
if not __debug__:
    raise SystemExit('Enable assertions')
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from itertools import product
import re

COLS = ('ice','byte_rough','byte_normal','continuous_rough','continuous_normal')
NAMES = ('rise','fall','mixed','tie')
DRAWS = range(18024,18040)
PARTS = range(4)

def sign(token):
    assert re.fullmatch(r'-?\d+\.\d{12}',token)
    x=D(token)
    def label(v):
        return int(v>D('1e-9'))-int(v< -D('1e-9'))
    lo,hi = label(x-D('5e-13')),label(x+D('5e-13'))
    if lo!=hi:
        raise ValueError('printed change cannot resolve tie band')
    return lo

def classify(pair):
    if 0 in pair:
        return 'tie'
    if pair[0]!=pair[1]:
        return 'mixed'
    return 'rise' if pair[0]==1 else 'fall'

def read(draw,omissions):
    assert __debug__
    table=[x.split() for x in draw.splitlines()]
    assert table[0]==['seed','partition',*COLS,'contrast_error','main_error','both_error']
    cells={}
    base,=[D(r[1]) for r in table if r[0]=='coarse']
    for row in table[1:65]:
        assert len(row)==10
        key=tuple(map(int,row[:2]))
        assert key not in cells
        s=list(map(sign,row[2:8]))
        assert s[0]==-1
        a,b=map(D,row[8:])
        assert abs(b-a-D(row[7]))<=D('1.5e-12') and min(a,b)>base+D('1e-9')
        cells[key]=s
    assert set(cells)==set(product(DRAWS,PARTS))
    for k in PARTS:
        sums=[sum(classify(cells[d,k][j:j+2])=='rise' for d in DRAWS) for j in (1,3)]
        assert table[65+k]==['joint',str(k),*map(str,sums)]
    rows=iter(omissions.splitlines())
    assert next(rows)=='seed partition metric initial reversing_ids tied_ids'
    misses={m:[set(),set()] for m in COLS}
    veto={key:set() for key in cells}
    for line in rows:
        if line.startswith('metric '):
            assert line=='metric flip_cells flip_deletions flip_pairs tie_cells tie_deletions tie_pairs'
            break
        d,k,m,direction,flips,ties=line.split()
        key=int(d),int(k)
        assert m not in veto[key] and int(direction)==cells[key][COLS.index(m)]
        assert flips!='-' or ties!='-'
        veto[key].add(m)
        for token,dest in zip((flips,ties),misses[m],strict=True):
            if token!='-':
                ids=list(map(int,token.split(',')))
                assert ids==sorted(set(ids)) and 0<=ids[0]<=ids[-1]<164
                dest.update((key,j) for j in ids)
        assert misses[m][0].isdisjoint(misses[m][1])
    for label,metrics in [(m,[m]) for m in COLS]+[('byte_union',COLS[1:3]),('continuous_union',COLS[3:])]:
        counts=[]
        for i in (0,1):
            entries=set().union(*(misses[m][i] for m in metrics))
            counts.extend((len({k for k,j in entries}),len(entries),len({j for k,j in entries})))
        assert next(rows).split()==[label,*map(str,counts)]
    assert list(rows)==['initial_joint never sometimes always','0 22 10 0','1 0 8 24']
    return cells,veto

def report(cells,veto):
    directions={key:(classify(s[1:3]),classify(s[3:5])) for key,s in cells.items()}
    print('byte / continuous',*NAMES)
    cross=Counter(directions.values())
    for a in NAMES:
        print(a,*(cross[a,b] for b in NAMES))
    print('direction precision selection n lower_error p0 p1 p2 p3 draws_0 draws_1 draws_2 draws_3 draws_4')
    for target in ('rise','fall'):
        for name,indices,channels in [('byte',[0],COLS[:3]),('continuous',[1],COLS[:1]+COLS[3:]),('both',[0,1],COLS)]:
            full={key for key,pair in directions.items() if all(pair[i]==target for i in indices)}
            stable={key for key in full if veto[key].isdisjoint(channels)}
            if target=='rise' and name=='byte':
                assert len(stable)==24
            for label,group in [('full',full),('stable',stable)]:
                parts=Counter(k for d,k in group)
                draws=Counter(sum((d,k) in group for k in PARTS) for d in DRAWS)
                assert sum(draws.values())==16 and sum(n*v for n,v in draws.items())==len(group)
                print(target,name,label,len(group),sum(cells[q][5]==-1 for q in group),
                      *(parts[k] for k in PARTS),*(draws[n] for n in range(5)))

if __name__=='__main__':
    folder=Path(__file__).parent
    report(*read((folder/'feature-draw.txt').read_text(),(folder/'feature-omit.txt').read_text()))
