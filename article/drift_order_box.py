"""Certify integer-grid slope radii with exact box bounds."""
from fractions import Fraction as F
from hashlib import sha256
from drift_order_slope import increments, constants, get_fields, GRID, HERE

PLAN = '3594271a4cb56f056569985c58cccad79853b821b4f0765cb20189de0ce3ac75'


def classify(a,k,limit=4095):
    active = [i for i,row in enumerate(a) if any(row)]
    free = len(a)-len(active)
    rows = [{j:a[i][u] for j,u in enumerate(active) if a[i][u]} for i in active]
    def mul(i,x):
        return sum(v*x[j] for j,v in rows[i].items())
    stack = [([F(GRID)]*len(rows),[F(k)]*len(rows))]
    trace = []
    while stack and len(trace)<limit:
        x,r = stack.pop()
        moves = []
        while True:
            n = len(moves)
            for i,row in enumerate(rows):
                if not r[i]:
                    continue
                g = mul(i,x)
                rad = sum(abs(v)*r[j] for j,v in row.items())
                if abs(g)>=rad:
                    side = -1 if g>=0 else 1
                    moves.append((i,side))
                    x[i] += side*r[i]
                    r[i] = F(0)
            if n==len(moves):
                break
        g = [mul(i,x) for i in range(len(rows))]
        value = sum(x[i]*v for i,v in enumerate(g))
        error = sum(r[i]*(2*abs(g[i])+sum(abs(v)*r[j] for j,v in row.items()))
                    for i,row in enumerate(rows))
        if value>error:
            trace.append((moves,'positive'))
            continue
        offset = len(x)*GRID-sum(x)
        if value<0 and abs(offset)<=free*k:
            v = [F(GRID)+(offset/free if free else 0)]*len(a)
            for i,t in zip(active,x,strict=True):
                v[i] = t
            trace.append((moves,'negative'))
            return 'negative',trace,v
        if not any(r):
            trace.append((moves,'unknown'))
            return 'unknown',trace,None
        i = max(range(len(r)),key=r.__getitem__)
        trace.append((moves,i))
        r[i] /= 2
        for sign in (1,-1):
            child = x.copy()
            child[i] += sign*r[i]
            stack.append((child,r.copy()))
    return ('unknown' if stack else 'positive'),trace,None


def search(a):
    lo,hi = 1059,1222
    k = hi-1
    while hi-lo>1:
        label,trace,witness = classify(a,k)
        yield k,label,trace,witness
        if label=='unknown':
            break
        if label=='positive':
            lo = k
        else:
            hi = k
        k = (lo+hi)//2


def main():
    assert __debug__ and sha256((HERE/'DriftOrderBoxPlan.md').read_bytes()).hexdigest()==PLAN
    a,_ = increments(get_fields(True)[2])
    active = sum(any(row) for row in a)
    print('active',active,'unused',len(a)-active)
    lo,hi = 1059,1222
    for k,label,trace,witness in search(a):
        print('radius',k,label,'nodes',len(trace),'root_fixed',len(trace[0][0]))
        if label=='positive':
            lo = k
        elif label=='negative':
            hi = k
    print('safe',lo,'negative',hi,'unresolved',hi-lo-1)


if __name__=='__main__':
    main()
