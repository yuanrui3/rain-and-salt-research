"""Conditional risks from all common weather words in one code interval."""
from fractions import Fraction
from quiet_storage import advance

SIZE = 1<<17
BITS = (0,3,12)


def rows(bits):
    states = [(0,1<<bits,1,1)]
    for t in range(17):
        nxt = []
        for x,y,n,_ in states:
            for g in (0,1):
                if bits:
                    s = 1<<bits
                    u,v = advance(x,g*s),advance(y,g*s)
                else:
                    den = 1<<(2*t)
                    u,v,s = 3*x+g*den,3*y+g*den,4*den
                hit = int(2*u<s<=2*v)
                nxt.append((u,v,n+hit,hit))
        states = nxt
    return [(n,h) for _,_,n,h in states]


def groups(k):
    groups = {}
    mask = (1<<k)-1
    for word in range(SIZE):
        bins = [0]*(mask+1)
        for j in range(18-k):
            bins[(word>>j)&mask] += 1
        key = word>>(18-k),word&(mask>>1),bytes(bins)
        groups.setdefault(key,[]).append(word)
    return list(groups.values())


def risk(data,blocks):
    varied = span = missed = 0
    pair = None
    loss = Fraction()
    for ids in blocks:
        values = [data[i][0] for i in ids]
        size = len(ids)
        good = sum(data[i][1] for i in ids)
        missed += min(good,size-good)
        low,high = min(values),max(values)
        if low!=high:
            varied += size
            loss += Fraction(size*sum(x*x for x in values)-sum(values)**2,size)
            if high-low>=span:
                p = ids[values.index(low)],ids[values.index(high)]
                if high-low>span or pair is None or p<pair:
                    span,pair = high-low,p
    return (varied,span,loss/SIZE,missed),pair


def report():
    data = {b:rows(b) for b in BITS}
    for k in range(1,6):
        blocks = groups(k)
        for b in BITS:
            (v,s,e,m),p = risk(data[b],blocks)
            print(k,b,len(blocks),v,s,format(float(e),'.9g'),m)
            if (k,b)==(2,0):
                for i in p:
                    print(format(i,'017b'),*data[b][i])


if __name__=='__main__':
    report()
