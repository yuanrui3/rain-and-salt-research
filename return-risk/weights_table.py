"""Pack conditional probabilities without retaining exact thresholds at decode."""
from bisect import bisect_left
from fractions import Fraction as Q
from probability import pack,read,weight

BITS = (1,4,8)


def prepare(edges,branches):
    if edges[0]!=0 or edges[-1]!=1 or any(l>=r for l,r in zip(edges,edges[1:])):
        raise ValueError('Invalid interval partition')
    words = []
    uncertainty = Q(0)
    for m,(cuts,steps) in sorted(branches.items()):
        previous = Q(0)
        for (lo,hi),changes in zip(cuts,steps,strict=True):
            if not previous<lo<=hi<1:
                raise ArithmeticError('Unordered change')
            previous = hi
            uncertainty += hi-lo
            i = bisect_left(edges,hi)-1
            l,r = edges[i:i+2]
            p,first = weight(l,r,lo,hi,1)
            codes = [first]
            for bits in BITS[1:]:
                other,code = weight(l,r,lo,hi,bits)
                assert p==other
                codes.append(code)
            for k,a,b in changes:
                if a==b:
                    raise ValueError('Expected effective transition')
                words.append(((i,m,k),p,a,b,tuple(codes)))
    if uncertainty>=Q(1,10**15):
        raise ArithmeticError('Insufficient enclosure precision')
    words.sort(key=lambda t:t[0])
    if any(x[0]==y[0] for x,y in zip(words,words[1:])):
        raise ArithmeticError('Repeated change within one record coordinate')
    if sum((r-l for l,r in zip(edges,edges[1:])),Q(0))!=1:
        raise ArithmeticError('Incomplete coverage')
    data = {}
    for j,bits in enumerate(BITS):
        codes = [item[-1][j] for item in words]
        raw = pack(codes,bits)
        assert len(raw)==(len(words)*bits+7)//8
        assert read(raw,len(words),bits)==codes
        data[bits] = raw
    return [w[:-1] for w in words],data,uncertainty


def assign(edges,words,data):
    # The runtime needs boundary observations to locate changes. The exact
    # probabilities returned here are used only by the offline evaluator.
    streams = [read(data[b],len(words),b) for b in BITS]
    output = {}
    for j,((i,m,k),p,a,b) in enumerate(words):
        q = tuple(streams[t][j]/((1<<width)-1) for t,width in enumerate(BITS))
        output.setdefault(m,[]).append((i,k,float(edges[i+1]-edges[i]),float(p),a,b,q))
    return output
