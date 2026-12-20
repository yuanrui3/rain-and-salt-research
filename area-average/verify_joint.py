"""Audit rational witness rows, including score differences and lamp labels."""
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = [('plane','2,3,4,5,6,7,8'),('outside','9,10,12'),
        ('plane_full','1,2,3,4,5,6,7,8'),('outside_full','9,10,11,12')]


def read(text):
    rows = [s.split() for s in text.splitlines()[2:]]
    assert len(rows)==16
    sets = {}
    for i,(key,lamps) in enumerate(KEYS):
        name,ids,singular,count,lower,upper = rows[4*i]
        assert name==key and ids==lamps
        n = len(ids.split(','))
        assert int(singular)>=0 and n<=int(count)<=2**n-1-int(singular)
        left,right = Q(lower),Q(upper)
        assert left<right and (left>0)==(i<2)
        vals = {}
        for mode,row in zip(('min','max','uniform'),rows[4*i+1:4*i+4]):
            assert row[:3]==['witness',name,mode] and len(row)==16
            w = list(map(Q,row[3].split(',')))
            assert min(w)>=0 and sum(w)==1 and len(w)==n
            if mode=='uniform':
                assert len(set(w))==1
            gap,sep,a,c = map(Q,row[4:8])
            error,b,d,first,second = map(Q,row[11:])
            assert min(a,b,c,d,first,second)>=0
            assert c-a==gap and right>=sep==second-first>=left and d-b==error
            assert a<=first and c<=second
            assert [f'{sqrt(v):.12e}' for v in (a,c)]==row[8:10]
            assert row[10]==('tie' if abs(sqrt(a)-sqrt(c))<=1e-9 else 'up' if gap>0 else 'down')
            vals[mode] = gap,sep,error,w
        assert vals['min'][0]<=left<=right<=vals['max'][0]
        assert vals['min'][0]<=vals['uniform'][0]<=vals['max'][0]
        sets[key] = vals,left,right
    return sets


def show(text):
    data = read(text)
    table = []
    for key,(vals,left,right) in data.items():
        numbers = (vals['min'][0],vals['max'][0],*vals['uniform'][:2])
        cells = [f'{float(v*10**9):+.3f}'.replace('-','−') for v in numbers]
        table.append(' | '.join(cells)+' |')
        print(key,'beyond pure',vals['min'][0]<left,vals['max'][0]>right)
        for label,(gap,sep,error,w) in vals.items():
            print(label,*(f'{float(v):.6e}' for v in (gap,sep,error)),
                  *(f'{float(x):.5f}' for x in w))

    doc = (HERE/'JointResults.md').read_text()
    assert all(doc.count(row)==1 for row in table),table


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    show((HERE/'joint.txt').read_text())
