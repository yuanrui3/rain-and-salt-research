"""Independent enumeration, centered arithmetic and frequency risks."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import quiet_order as q


def trace(word,bits):
    half = (1<<bits)//2 if bits else 1
    a,b = -half,half
    count = 1
    for bit in word:
        g = half if bit=='1' else -half
        a,b = 3*a+g,3*b+g
        if bits:
            a,b = round(a/4),round(b/4)
        else:
            half *= 4
        split = int(a<0<=b)
        count += split
    return count,split


def check():
    words = [format(i,'017b') for i in range(131072)]
    data = {}
    for bits,total,last in [(0,815458,1910),(3,524268,18),(12,814290,1918)]:
        vals = [trace(w,bits) for w in words]
        assert vals==q.rows(bits)
        assert sum(x for x,h in vals)==total and sum(h for x,h in vals)==last
        data[bits] = vals
    previous = [0]*len(words)
    bounds = {b:(100,131072) for b in data}
    for k in range(1,6):
        classes = defaultdict(list)
        for i,w in enumerate(words):
            hist = Counter(w[j:j+k] for j in range(18-k))
            key = (w[:k-1],w[18-k:],tuple(sorted(hist.items())))
            classes[key].append(i)
        blocks = list(classes.values())
        assert blocks==q.groups(k)
        del classes
        for ids in blocks:
            assert len({previous[i] for i in ids})==1
            for i in ids:
                previous[i] = ids[0]
        for b,vals in data.items():
            varied = span = errors = 0
            score = Fraction()
            for ids in blocks:
                counts = Counter(vals[i][0] for i in ids)
                end = Counter(vals[i][1] for i in ids)
                errors += min(end[0],end[1])
                if len(counts)>1:
                    varied += len(ids)
                    span = max(span,max(counts)-min(counts))
                    score += Fraction(sum((x-y)**2*counts[x]*counts[y]
                                          for x,y in combinations(counts,2)),len(ids))
            risk,pair = q.risk(vals,blocks)
            assert risk==(varied,span,score/131072,errors)
            assert risk[2]<=bounds[b][0] and errors<=bounds[b][1]
            bounds[b] = risk[2:]
            if (k,b)==(2,0):
                i,j = pair
                assert previous[i]==previous[j] and vals[j][0]-vals[i][0]==span
                assert pair==min((min(i for i in ids if vals[i][0]==low),
                                  min(i for i in ids if vals[i][0]==high))
                                 for ids in blocks
                                 for low,high in [(min(vals[i][0] for i in ids),max(vals[i][0] for i in ids))]
                                 if high-low==span)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    out = StringIO()
    with redirect_stdout(out):
        q.report()
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietOrder.md').read_text()
