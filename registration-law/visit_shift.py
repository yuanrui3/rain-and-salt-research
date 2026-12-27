"""Sharp coupling bounds for the probability of a four-way material win."""
from fractions import Fraction as F
from pathlib import Path

BUDGETS = (F(0),F(1,20),F(1,5),F(1,2),F(1))


def extremes(a,b,c,d):
    if not (0<=d<=1 and max(0,a+b-1)<=c<=min(a,b)<=max(a,b)<=1):
        raise ValueError('invalid areas or change budget')
    return max(0,a+b-1,c-d/2),min(a,b,c+d/2)


def archive(root=None):
    path = (root or Path(__file__).resolve().parent.parent)/'shared-shift/results.txt'
    rows = [s.split() for s in path.read_text().splitlines()]
    def area(tag,symbol,n):
        record, = [r for r in rows if r[:3]==['12',tag,symbol*n]]
        return tuple(F(int(x),int(record[5])) for x in record[3:5])
    return {key:(area('both_8s',s,2),area('both_12s',s,2),area('both_times',s,4))
            for key,s in [('neural','-'),('table','+')]}


def enclose(a,b,c,d):
    lower = tuple(max(0,x+y-1,z-d/2) for x,y,z in zip(a,b,c))
    upper = tuple(min(x,y,z+d/2) for x,y,z in zip(a,b,c))
    return lower,upper


def decision(pair):
    l,h = pair
    return 'yes' if l>=F(1,10) else 'no' if h<F(1,10) else 'open'


def report(root=None):
    for name,(a,b,c) in archive(root).items():
        print(name,'shared',*c,'redraw',*(x*y for x,y in zip(a,b)))
        for d in BUDGETS:
            low,high = enclose(a,b,c,d)
            down = tuple(max(0,min(d/2,z,1-x-y+z)) for x,y,z in
                         zip(reversed(a),reversed(b),c))
            up = tuple(max(0,min(d/2,x-z,y-z)) for x,y,z in zip(a,b,reversed(c)))
            print(d,*low,*high,decision(down),decision(up))


if __name__=='__main__':
    report()
