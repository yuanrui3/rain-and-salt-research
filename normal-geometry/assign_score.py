"""Two high lights assigned to registered sites. No fitting or lighting changes between cells."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from math import comb
from pathlib import Path

from fixed_matrix import MARGIN,U,truncate


def project(records):
    """Accumulate the two squared contrasts in units of 1/(2 U²)."""
    rows = []
    for field in records:
        pair = []
        for j in range(16):
            vecs = [truncate(cell[j]) for cell in field]
            x,y,z = (a-b-c+d for a,b,c,d in zip(*vecs))
            pair.append(((x+z)**2,(y+z)**2))
        rows.append(pair)
    return rows


def decimal_check(records,ids,totals):
    """Recompute both lamp responses independently before aggregating over storms."""
    with localcontext() as ctx:
        ctx.prec = 60
        for j,(x,y) in enumerate(totals):
            scores = [D(0),D(0)]
            for i in ids:
                values = [[],[]]
                for cell in records[i]:
                    raw = [D.from_float(float(t)) for t in cell[j]]
                    norm = (2*sum(t*t for t in raw)).sqrt()
                    for k in range(2):
                        v = (raw[k]+raw[2])/norm
                        assert v>0
                        values[k].append(v)
                for k,(a,b,c,d) in enumerate(values):
                    scores[k] += ((a-c)-(b-d))**2
            for t,v in zip((x,y),scores):
                assert abs(D(t)/(2*U**2)-v)/len(ids)<=D('1e-19')


def aggregate(records,rows,ids):
    totals = [(sum(rows[i][j][0] for i in ids),sum(rows[i][j][1] for i in ids))
              for j in range(16)]
    decimal_check(records,ids,totals)
    return totals


def table(path):
    """Integer sums in ordinary bitmask order."""
    delta = [y-x for x,y in path]
    values = [sum(x for x,y in path)]
    for mask in range(1,1<<len(path)):
        bit = mask & -mask
        values.append(values[mask-bit]+delta[bit.bit_length()-1])
    return values


def classify(paths,scale,margin=MARGIN):
    n = len(paths[0])
    if len(paths)!=2 or n==0 or len(paths[1])!=n or margin<0 or scale<=0:
        raise ValueError('two paths, equal counts, positive scale and nonnegative margin required')
    data = [table(path) for path in paths]
    lo,hi = [[None]*(n+1) for _ in paths],[[None]*(n+1) for _ in paths]
    count = [0]*(n+1)
    examples = [[None,None] for _ in count]
    cutoff = (margin.numerator*scale)//margin.denominator
    for mask,values in enumerate(zip(*data)):
        k = mask.bit_count()
        for p,v in enumerate(values):
            if not count[k] or v<lo[p][k]:
                lo[p][k] = v
            if not count[k] or v>hi[p][k]:
                hi[p][k] = v
        count[k] += 1
        if min(values)>cutoff and examples[k][0] is None:
            examples[k][0] = mask
        if max(values)<-cutoff and examples[k][1] is None:
            examples[k][1] = mask
    for p,path in enumerate(paths):
        origin = sum(x for x,y in path)
        increments = sorted(y-x for x,y in path)
        for k in range(n+1):
            assert lo[p][k]==origin+sum(increments[:k])
            assert hi[p][k]==origin+sum(increments[n-k:])
    for k in range(n+1):
        assert count[k]==comb(n,k)
        a = F(min(v[k] for v in lo),scale)-margin
        b = F(max(v[k] for v in hi),scale)+margin
        positive,negative = examples[k]
        status = ('positive' if a>0 else 'negative' if b<0 else
                  'mixed' if positive is not None and negative is not None else 'unresolved')
        yield k,count[k],a,b,positive,negative,status


def archive():
    saved = {}
    for line in Path(__file__).with_name('fixed.txt').read_text().splitlines():
        f = line.split()
        if f[0]=='case':
            case = tuple(f[1:3])
        if f[0]=='matrix':
            xx,xy,yy,xz,yz,zz = map(F,f[2:])
            key = (*case,int(f[1]))
            assert key not in saved
            saved[key] = ((xx+2*xz+zz)/2,(yy+2*yz+zz)/2)
    assert len(saved)==8
    return saved


def main():
    from score import observations
    saved = archive()
    inputs = {(arm,name):(a,b) for arm,name,a,b in observations()}
    for frost in ('byte','continuous'):
        raw = [inputs[arm,frost] for arm in ('main','both')]
        for arm in raw:
            for field in arm:
                assert field.shape==(164,4,16,3) and field.dtype.name=='float64'
        squared = [[project(field) for field in arm] for arm in raw]
        for group in ('all','omit30'):
            ids = [i for i in range(164) if group=='all' or i!=30]
            scale = 2*U**2*16*len(ids)
            print('case',frost,group,scale)
            paths = []
            for p in range(2):
                low,high = [aggregate(raw[a][p],squared[a][p],ids) for a in range(2)]
                gaps = [(b-x,c-y) for (x,y),(b,c) in zip(low,high)]
                assert tuple(F(sum(v),scale) for v in zip(*gaps))==saved[frost,group,p]
                paths.append(gaps)
                for j,(x,y) in enumerate(gaps):
                    print('site',p,j,x,y)
            for k,n,a,b,pos,neg,status in classify(paths,scale):
                print('range',k,n,a,b,'-' if pos is None else pos,'-' if neg is None else neg,status)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
