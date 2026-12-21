"""Prepare rational local light witnesses, preserving the registered input fields."""
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal as D,localcontext

from fixed_matrix import truncate,U,MARGIN,PAIRS
from local_bound import certified,propose,response

HERE = Path(__file__).resolve().parent


def matrices(field,ids):
    result = []
    for j in range(16):
        sums = [0]*6
        for i in ids:
            cells = [truncate(cell[j]) for cell in field[i]]
            delta = [a-b-c+d for a,b,c,d in zip(*cells)]
            for k,(x,y) in enumerate(PAIRS):
                sums[k] += delta[x]*delta[y]
        result.append(tuple(F(v,len(ids)*U**2) for v in sums))
    return result


def average(values):
    vals = list(values)
    return F(sum(vals),len(vals))


def recover_controls():
    common,sites = {},{}
    for line in (HERE/'fixed.txt').read_text().splitlines():
        words = line.split()
        if words[0]=='case':
            key = tuple(words[1:3])
        elif words[0]=='matrix':
            common[*key,int(words[1])] = tuple(map(F,words[2:]))
    for line in (HERE/'assign.txt').read_text().splitlines():
        words = line.split()
        if words[0]=='case':
            key = tuple(words[1:3])
            scale = int(words[3])
        elif words[0]=='site':
            p,j,x,y = map(int,words[1:])
            sites[*key,p,j] = (F(16*x,scale),F(16*y,scale))
    assert len(common)==8 and len(sites)==128
    return common,sites


def validate_inputs(qs,key,common,sites):
    assert len(qs)==16
    assert tuple(map(average,zip(*qs)))==common[key]
    for j,q in enumerate(qs):
        assert (response(q,(1,0)),response(q,(0,1)))==sites[*key,j]


def decimal_replay(field,ids,points,expected):
    with localcontext() as ctx:
        ctx.prec = 60
        def dec(v):
            return D(v.numerator)/D(v.denominator)
        for j,(x,y) in enumerate(points):
            a,b = dec(x),dec(y)
            norm = (a*a+b*b+1).sqrt()
            total = D(0)
            for i in ids:
                samples = []
                for cell in field[i]:
                    u,v,w = [D.from_float(float(z)) for z in cell[j]]
                    denom = norm*(u*u+v*v+w*w).sqrt()
                    raw = (a*u+b*v+w)/denom
                    assert raw>0
                    samples.append(raw)
                s,t,r,h = samples
                total += ((s-r)-(t-h))**2
            assert abs(total/len(ids)-dec(response(expected[j],(x,y))))<=D('1e-19')


def difference(low,high):
    return [tuple(b-a for a,b in zip(x,y)) for x,y in zip(low,high)]


def one_side(paths,sign):
    # Both fields are tried on both paths. Choose one common feasible
    # witness by minimizing the larger of its two signed evaluations.
    plans = []
    bounds = []
    for path in paths:
        triplets = []
        for q in path:
            signed = tuple(sign*t for t in q)
            t,b,p = propose(signed)
            assert certified(signed,t,b) and b<=response(signed,p)
            triplets.append((t,b,p))
        bounds.append(average(b for _,b,_ in triplets))
        plans.append(triplets)
    fields = [[p for _,_,p in triplets] for triplets in plans]
    def upper(field):
        return max(average(sign*response(q,p) for q,p in zip(path,field)) for path in paths)
    index = min(range(2),key=lambda j:upper(fields[j]))
    interval = min(bounds)-MARGIN,upper(fields[index])+MARGIN
    assert interval[0]<=interval[1]
    return plans,index,interval


def main():
    from score import observations
    common,sites = recover_controls()
    fields = {(arm,frost):(x,y) for arm,frost,x,y in observations()}
    for frost in ('byte','continuous'):
        raw = [fields[tag,frost] for tag in ('main','both')]
        for arm in raw:
            for field in arm:
                assert field.shape==(164,4,16,3) and field.dtype.name=='float64'
        for group in ('all','omit30'):
            print('case',frost,group)
            ids = [i for i in range(164) if group=='all' or i!=30]
            arms = [[matrices(field,ids) for field in arm] for arm in raw]
            paths = [difference(a,b) for a,b in zip(*arms)]
            for k,qs in enumerate(paths):
                validate_inputs(qs,(frost,group,k),common,sites)
                for j,q in enumerate(qs):
                    print('matrix',k,j,*q)
            for sign in [1,-1]:
                plans,index,interval = one_side(paths,sign)
                for k,plan in enumerate(plans):
                    for j,(t,b,p) in enumerate(plan):
                        print('certificate',sign,k,j,t,b,*p)
                points = [p for _,_,p in plans[index]]
                for arm in range(2):
                    for k in range(2):
                        decimal_replay(raw[arm][k],ids,points,arms[arm][k])
                print('bound',sign,index,*interval)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
