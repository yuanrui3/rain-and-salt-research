"""Tiny vertex oracle, invariances and checks on the reported distances."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import pair_mass as m


def exhaustive(values, labels):
    # Work in units of the original point mass. Within any linear region all
    # but at most two coordinates at a tie vertex can be chosen from 0,1,2.
    n = len(values)
    trial = []
    for rows in product(range(3),repeat=n):
        if any(sum(x-1 for x,k in zip(rows,labels) if k==g) for g in set(labels)):
            continue
        start = sum(x*d for x,d in zip(rows,values))
        distance = sum(abs(x-1) for x in rows)
        if start==0:
            trial.append(F(distance,2*n))
        for i,j in combinations(range(n),2):
            if labels[i]!=labels[j] or values[i]==values[j]:
                continue
            change = F(start)/(values[i]-values[j])
            a,b = rows[i]-change,rows[j]+change
            if 0<=a<=2 and 0<=b<=2:
                cost = distance-abs(rows[i]-1)-abs(rows[j]-1)+abs(a-1)+abs(b-1)
                trial.append(F(cost)/(2*n))
    return min(trial,default=None)


def run(d,k):
    result = m.solve(d,k)
    distance = m.check(d,k,result)
    assert distance==exhaustive(d,k)
    return distance,result[2]


def verify():
    for d in product((-1,0,2),repeat=4):
        for k in ((0,0,0,0),(0,0,1,1),(0,1,1,1),(0,1,2,3)):
            got = run(d,k)
            rev = tuple(-F(x,7) for x in reversed(d))
            assert run(rev,k[::-1])==got
    assert run((1,1,1),(0,0,0))==(None,False)
    assert run((0,0,0),(0,0,0))==(0,False)
    assert run((0,2),(0,0))==(F(1,2),False)
    assert run((-1,1,2),(0,0,0))==(F(2,9),True)
    assert run((-1,1,2),(0,0,1))==(F(1,3),False)
    assert run((-1,1,2),(0,1,2))==(None,False)
    assert run((3,-3,1,1,1),(0,0,1,1,1))==(F(1,10),True)
    text = Path(__file__).with_name('PairMass.md').read_text()
    for name,old,new,results in m.compare():
        (fixed,f_yes),(free,u_yes) = results
        assert f_yes and u_yes and 0<free<=fixed<new
        assert 0<abs(new-old)<F(6,10**12)
        assert (fixed==free)==name.startswith('continuous_')
        cells = [name,format(float(new),'.8f'),format(float(new-old),'+.4e'),
                 format(float(fixed),'.10f'),format(float(free),'.10f')]
        assert '| '+' | '.join(cells)+' |' in text
        print(*cells[:4],'yes',cells[4],'yes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
