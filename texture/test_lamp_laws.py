"""Check saved rational witnesses and article independently of the transfer code."""
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = ['Z','45+X','45+Y','45-X','45-Y','75+X','75+Y','75-X','75-Y']
GOALS = [F(-1,10**12),F(0)]
POSITIONS = list(product(range(4),repeat=2))


def data(text):
    out = {key:{} for key in POSITIONS}
    for row in csv.DictReader(text.splitlines(),delimiter=' '):
        key = int(row['x']),int(row['y'])
        name = row['lamp']
        assert name not in out[key]
        out[key][name] = F(Decimal(row['compact']))-F(Decimal(row['full']))
    assert all(set(x)==set(NAMES) for x in out.values())
    return out


def totals(gaps):
    # Select the lamps kept at weight 1/9. Replace the rest with a maximum.
    m = max(gaps.values())
    return [max((sum(kept)+k*m)/9 for kept in combinations(gaps.values(),9-k))
            for k in range(9)]


def expected(gaps,p):
    return sum(gaps[k]*p[k] for k in NAMES)


def rounded(x,scale,digits):
    with localcontext() as ctx:
        ctx.prec = 60
        return f'{Decimal(x.numerator*scale)/x.denominator:.{digits}f}'


def percent(v):
    return 'Unreachable' if v is None else rounded(v,100,6)+'%'


def check(table,text,article):
    lines = text.splitlines()
    assert lines[0].split() == ['x','y','target','uniform','distance','expected',*NAMES]
    assert len(lines)==33
    records = {}
    for line in lines[1:]:
        x,y,target,avg,*values = line.split()
        key = int(x),int(y)
        goal = F(target)
        assert (key,goal) not in records and goal in GOALS and len(values)==11
        knots = totals(table[key])
        assert F(avg)==knots[0]<goal
        if knots[-1]<goal:
            assert values==['NA']*11
            records[key,goal] = None,None
            continue
        r,value,*weights = map(F,values)
        p = dict(zip(NAMES,weights,strict=True))
        assert min(weights)>=0 and sum(weights)==1
        assert sum(abs(v-F(1,9)) for v in weights)==2*r
        assert expected(table[key],p)==value==goal
        j = next(i for i,z in enumerate(knots) if z>=goal)
        assert knots[j-1]<goal<=knots[j]
        assert 9*r==j-1+(goal-knots[j-1])/(knots[j]-knots[j-1])
        # Test both sides of the first crossing, including a knot hit.
        def envelope(radius):
            lo = min(7,int(9*radius))
            return knots[lo]+(9*radius-lo)*(knots[lo+1]-knots[lo])
        assert envelope((r+F(j-1,9))/2)<goal
        if knots[-1]>goal:
            right = j if knots[j]>goal else j+1
            assert envelope((r+F(right,9))/2)>goal
        records[key,goal] = r,p
    assert set(records)==set(product(POSITIONS,GOALS))
    assert all(sum(records[k,g][0] is None for k in POSITIONS)==5 for g in GOALS)
    assert min(POSITIONS,key=lambda k:abs(sum(table[k].values())))==(3,3)
    for key in POSITIONS:
        mean = sum(table[key].values())/9
        a,b = (percent(records[key,g][0]) for g in GOALS)
        row = f'| {key} | {rounded(mean,10**9,4)} | {a} | {b} |'
        assert article.count(row)==1
    for label,g in zip(['Lose strict advantage','Equal expected error'],GOALS,strict=True):
        best = min(r for (k,t),(r,p) in records.items() if t==g and r is not None)
        assert [k for k in POSITIONS if records[k,g][0]==best]==[(1,3)]
        p = records[(1,3),g][1]
        assert [k for k in POSITIONS if expected(table[k],p)>=g]==[(1,3)]
        assert p['75+X']==0 and 0<p['75-X']<F(1,9)<p['75+Y']
        assert sum(v==F(1,9) for v in p.values())==6
        assert f"| {label} | 0% | {percent(p['75-X'])} | {percent(p['75+Y'])} |" in article
    assert '**18.979504%**' in article and 'At five positions' in article


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    table = data((ROOT/'defrost_light.txt').read_text())
    raw = (ROOT/'lamp_laws.txt').read_text()
    article = (ROOT/'LampMix.md').read_text()
    check(table,raw,article)
    rows = raw.splitlines()
    edited = rows[1].split()
    idx = range(6,len(edited))
    i,j = min(idx,key=lambda k:F(edited[k])),max(idx,key=lambda k:F(edited[k]))
    edited[i],edited[j] = edited[j],edited[i]
    corrupt = [(raw.replace(rows[1],' '.join(edited)),article),
               (raw.replace(rows[1],rows[2]),article),
               (raw.replace('NA','0',1),article),
               (raw.replace(rows[1].split()[4],'0'),article)]
    for token in ('18.979504%', '3.242429%', '41.100996%', '-67.1732', 'At five positions'):
        corrupt.append((raw,article.replace(token,'?')))
    for number,(bad,doc) in enumerate(corrupt,1):
        assert (bad,doc)!=(raw,article)
        try:
            check(table,bad,doc)
        except AssertionError:
            continue
        raise AssertionError(f'corruption {number} accepted')
    print('PASS 32 boundaries, exact distributions, two tables and nine mutations')
