"""Read-only check of what pooled exposure rankings identify on the archived grid."""
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path

LABELS = ('lower','tie','higher')
GRID = set(range(2,15))-{8}


def direction(delta):
    return 'higher' if delta>D('1e-10') else 'lower' if delta<D('-1e-10') else 'tie'


def tally(data):
    counts = [Counter(),Counter()]
    groups = defaultdict(Counter)
    for pooled,interaction in data:
        groups[pooled][interaction]+=1
        for col,(p,i) in enumerate(zip(pooled,interaction,strict=True)):
            if p==i:
                category = 'joint' if p=='tie' else 'agree'
            else:
                category = 'one' if 'tie' in (p,i) else 'oppose'
            counts[col][category]+=1
    ceiling = sum(max(v.values()) for v in groups.values())
    # Every input key can be assigned any of nine ordered output pairs.
    possible = list(product(LABELS,repeat=2))
    direct = sum(max(sum(p==key and i==prediction for p,i in data)
                     for prediction in possible) for key in set(p for p,i in data))
    assert ceiling==direct
    return counts,groups,ceiling


def read(text,material):
    records = {}
    directions = {}
    for line in text.splitlines():
        row = line.split()
        if row[0]!=material or not row[1].isdigit():
            continue
        k = int(row[1])
        if row[2]=='directions':
            assert k not in directions and len(row)==7
            directions[k] = tuple(row[3:])
            continue
        key = (k,int(row[2]),row[3])
        assert key not in records and len(row)==10
        a,b,*parts = map(D,row[4:])
        assert min(a,b,*parts)>=0
        alt = (4*parts[-1].sqrt(),sum(parts).sqrt())
        assert max(abs(a-alt[0]),abs(b-alt[1]))<D('1e-14')
        records[key]=(a,b,*alt)
    assert set(records)==set(product(GRID,(0,90,120),('close','matching')))
    assert set(directions)==GRID
    for k in sorted(GRID):
        result = tuple(direction(records[k,120,t][j]-records[k,90,t][j])
                       for j in range(4) for t in ('close','matching'))
        assert result[:4]==result[4:]==directions[k]
        yield result[2:4],result[:2]


def test():
    assert direction(D('1e-10'))==direction(D('-1e-10'))=='tie'
    a,b=('lower','higher'),('tie','higher')
    counts,groups,ceiling=tally([(a,a),(a,b),(a,b),(b,a)])
    assert ceiling==3 and counts[0]['one']==3 and counts[1]['agree']==4
    assert tally([(b,b)])[0][0]['joint']==1
    assert tally([(a,a[::-1])])[0][1]['oppose']==1


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    with localcontext() as ctx:
        ctx.prec=50
        root = Path(__file__).parent
        text = (root/'window.txt').read_text()
        doc = (root/'Proxy.md').read_text()
        guide = (root.parent/'article/Evidence.md').read_text()
        for material in ('reference','neural'):
            data = list(read(text,material))
            counts,groups,ceiling=tally(data)
            assert counts==[Counter(oppose=6,agree=5,joint=1),Counter(oppose=5,agree=7)]
            assert ceiling==8 and len(groups)==5
            assert 'at most eight of the 12 weather pairs' in doc
            assert 'six of 12 weather pairs' in guide and 'disagreed on five pairs' in guide
            assert 'six pairs at closing time and five over the matching exposure' in doc
            for key,values in groups.items():
                start = '| '+', '.join(key).capitalize().replace('Tie,','Tied,')+' | '
                row, = [s for s in doc.splitlines() if s.startswith(start)]
                items,best = row.removesuffix(' |')[len(start):].split(' | ')
                assert int(best)==max(values.values())
                expected = {'/'.join(k).replace('tie/','tied/')+' × '+str(v) for k,v in values.items()}
                items = items.lower().replace(' and ',', ').split(', ')
                assert len(items)==len(expected) and set(items)==expected
    print('PASS exposure labels, grouping and maximum exact agreement for both materials')
