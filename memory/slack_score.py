"""Only the 512-night training prefix, with both solver steps in one fold."""
from bisect import bisect_right
from fractions import Fraction as F
from recovery import grid
from slack import fit,extrema,replay
from slack_audit import audit
from stable_score import load,ROOT


def folds():
    for j in range(4):
        test = [i for i in range(512) if i//4%4==j]
        assert test==[i+4*j+k for i in range(0,512,16) for k in range(4)]
        train = sorted(set(range(512))-set(test))
        assert len(train)==384 and len(test)==128
        yield train,test


def encode(nights,indices):
    return [tuple(tuple(grid(x) for x in h) for h in nights[i]) for i in indices]


def windows(data):
    return [tuple(sorted((a[j],b[j]))) for j in (0,1) for a,b in data]


def charge(pair):
    (a,b),(c,d) = pair
    return abs((F(b)-F(a))-(F(d)-F(c)))/2


def stats(data,ranges,weights):
    spans = windows(data)
    counts = [(a,b,1) for a,b in spans]
    costs = [(a,b,w) for (a,b),w in zip(spans,weights,strict=True)]
    paths = {'upper':tuple(hi for lo,hi in ranges),
             'middle':tuple((lo+hi)//2 for lo,hi in ranges)}
    for name,items in [('count',counts),('cost',costs)]:
        low,high = extrema(ranges,items)
        assert audit(ranges,items)==(low[0],high[0])
        paths[name+'_min'] = low[1]
        paths[name+'_max'] = high[1]
    out = {}
    n = len(data)
    for name,path in paths.items():
        assert len(path)==len(ranges) and all(l<=x<=h for (l,h),x in zip(ranges,path))
        label = lambda x:bisect_right(path,x)
        changes = sum(label(a)!=label(b) for pair in data for a,b in pair)
        totals = []
        for j in (0,1):
            hit = [i+j*n for i,(a,b) in enumerate(data) if label(a[j])==label(b[j])]
            assert len(hit)==replay(path,counts[n*j:n*j+n])
            value = sum((weights[k] for k in hit),F(0))
            assert value==replay(path,costs[n*j:n*j+n])
            totals.extend((len(hit),value))
        a,b,c,d = totals
        out[name] = changes,a,b/n,c,d/n,a+c,(b+d)/(2*n),path
    for key,k in [('count',5),('cost',6)]:
        assert all(out[key+'_min'][k]<=row[k]<=out[key+'_max'][k] for row in out.values())
    return out


def run(nights,endpoints):
    pooled = {}
    for j,(train,test) in enumerate(folds()):
        observed = windows(encode(nights,train))
        ranges = fit(observed)
        ticks = {v for p in observed for v in p}
        data = encode(nights,test)
        weights = [charge(endpoints[step][i]) for step in (0,1) for i in test]
        rows = stats(data,ranges,weights)
        upper = rows['upper'][-1]
        ties = sum(a==b for a,b in windows(data))
        yield 'fold',j,len(ranges),int(len(ranges)<=31),ties,rows['count_min'][5]-ties
        assert rows['count_min'][5]>=ties
        for name,row in rows.items():
            path = row[-1]
            assert all(bisect_right(path,t)==bisect_right(upper,t) for t in ticks)
            assert all(a==b or bisect_right(path,a)!=bisect_right(path,b) for a,b in observed)
            yield 'score',j,name,*row[:-1],','.join(map(str,path)) or '-'
            dest = pooled.setdefault(name,[0]*7)
            for i,v in enumerate(row[:-1]):
                dest[i] += v/4 if i in (2,4,6) else v
    for name,row in pooled.items():
        yield 'pooled',name,*row
    diff = pooled['cost_max'][6]-pooled['cost_min'][6]
    yield 'difference',diff,'reject' if diff>F(1,10**12) else 'retain'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for row in list(run(*load(ROOT,512))):
        print(*row)
