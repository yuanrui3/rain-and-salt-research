"""Check decisions with decimal arithmetic and retain all sixteen layout cases."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINS = tuple(product(range(4),repeat=2))
MODES = ('Chart','Linear','Arc')
COMPARISONS = (('Linear','Chart'),('Arc','Linear'))
GROUPS = tuple(product(('0','5'),('plane','outside')))
CASES = tuple(product(('2','8','12','14','16'),('analytic','table','neural')))


def sign(x):
    return 'tie' if abs(x)<=D('1e-12') else 'win' if x<0 else 'loss'


def parse(lines,cases=CASES):
    source,normal,light,decisions = {},{},{},{}
    def put(target,key,data):
        assert key not in target
        target[key] = data
    def clips(row):
        a,b,c,d = map(int,row)
        assert min(a,b,c,d)>=0 and max(a+b,c+d)<=221*24
        return a,b,c,d
    def values(row):
        result = tuple(map(D,row))
        assert all(x.is_finite() and x>=0 for x in result)
        return result
    for line in lines:
        kind,t,material,*rest = line.split()
        case = t,material
        if kind=='source':
            put(source,case,clips(rest))
        elif kind=='decision':
            left,right,x,y,result,*parts = rest
            put(decisions,(case,(left,right),(int(x),int(y))),(result,parts))
        else:
            mode,x,y,*data = rest
            key = case,mode,(int(x),int(y))
            if kind=='normal':
                e,d = values(data[:2])
                assert e<=2 and d<=2*e+D('1e-12')
                put(normal,key,(e,d,clips(data[2:])))
            else:
                assert kind=='light'
                w,g,r,a,b = data
                signal,endpoint,error = values((r,a,b))
                assert error<=2*endpoint+D('1e-12')
                put(light,(*key,(w,g)),(signal,endpoint,error))
    assert set(source)==set(cases)
    assert set(normal)==set(product(cases,MODES,ORIGINS))
    assert set(light)==set(product(cases,MODES,ORIGINS,GROUPS))
    assert set(decisions)==set(product(cases,COMPARISONS,ORIGINS))
    for c,k in product(cases,GROUPS):
        assert len({light[c,m,o,k][0] for m,o in product(MODES,ORIGINS)})==1
    for (case,pair,origin),(verdict,parts) in decisions.items():
        a,b = pair
        results = [sign(light[case,a,origin,k][2]-light[case,b,origin,k][2]) for k in GROUPS]
        assert results==parts
        assert verdict==('pass' if parts==['win']*4 else 'fail')
    return source,normal,light,decisions


def summarize(parsed,case,pair):
    _,_,light,decisions = parsed
    a,b = pair
    passes = [o for o in ORIGINS if decisions[case,pair,o][0]=='pass']
    ranges = []
    for k in GROUPS:
        changes = [light[case,a,o,k][2]-light[case,b,o,k][2] for o in ORIGINS]
        tags = [sign(v) for v in changes]
        flips = sum({tags[0],tag}=={'win','loss'} for tag in tags)
        ranges.append((changes[0],min(changes),max(changes),flips,tags.count('tie')))
    return passes,ranges


def markdown(data):
    def row(*cells):
        return '| '+' | '.join(map(str,cells))+' |'
    header = [row('Time','Material','Comparison','At origin','Passing layouts','Strict reversals','Ties'),
              row(*(['---']*7))]
    table = list(header)
    for c,p in product(CASES,COMPARISONS):
        passes,ranges = summarize(data,c,p)
        table.append(row(*c,' vs '.join(p),'pass' if (0,0) in passes else 'fail',
                         len(passes),sum(v[3] for v in ranges),sum(v[4] for v in ranges)))
    detail = [row('Width','Lamps','At origin','Minimum','Maximum','Reversals','Ties'),row(*(['---']*7))]
    passed,ranges = summarize(data,('8','analytic'),COMPARISONS[0])
    for (w,g),(*triple,f,t) in zip(GROUPS,ranges,strict=True):
        detail.append(row(w,g,*(f'{v*1000:.8f}' for v in triple),f,t))
    return passed,'\n'.join(detail),'\n'.join(table)


if __name__=='__main__':
    print(*markdown(parse((HERE/'block.txt').read_text().splitlines())),sep='\n\n')
