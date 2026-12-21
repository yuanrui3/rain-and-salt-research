"""Fixed-grid little-endian binary16 diagnostic with exact decoded arithmetic."""
from fractions import Fraction as Q
from struct import pack, unpack


def rounded(values):
    fmt = '<'+str(len(values))+'e'
    data = pack(fmt,*map(float,values))
    return data, list(map(Q,unpack(fmt,data)))


def error(rows, decoded):
    assert len(decoded)==len(rows) and all(len(x)==len(y) for x,y in zip(decoded,rows))
    return max(abs(d/r-1) for row,out in zip(rows,decoded)
               for r,d in zip(row,out))


def direct(rows):
    raw,out = rounded([v for row in rows for v in row])
    n = len(rows[0])
    return raw,error(rows,[out[i:i+n] for i in range(0,len(out),n)])


def encode(rows, curve, params):
    n = len(rows[0])-2
    assert len(curve)==n+2 and curve[0]==0 and curve[-1]==1
    assert len(params)==len(rows)
    raw,out = rounded(curve[1:-1]+[v for pair in params for v in pair])
    q = [Q(0)]+out[:n]+[Q(1)]
    assert sorted(q)==q
    decoded = [[b+g*x for x in q] for b,g in zip(out[n::2],out[n+1::2])]
    return raw,error(rows,decoded)
