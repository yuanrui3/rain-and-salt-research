"""Minimum missing visits needed to recover a full-record temperature slope."""
from fractions import Fraction as F
from math import inf
from pathlib import Path
import sys

from floor_fit import boxes,GRID
from measure import HERE,read
from trend import requirements,verify
from skip_block import block


def retained(t,deleted):
    keep = [i for i in range(len(t)) if i not in deleted]
    assert keep[0]==0 and keep[-1]==len(t)-1
    return {i:int(t[i]>t[p]) for p,i in zip(keep,keep[1:])}


def matches(pairs,flags):
    return any(i in flags and j in flags and flags[i]==flags[j] for i,j in pairs)


def first_witness(t,pairs):
    best = None
    for i,j in pairs:
        for p in range(i):
            for q in range(i,j):
                if (t[i]>t[p])!=(t[j]>t[q]):
                    continue
                deleted = tuple(range(p+1,i))+tuple(range(q+1,j))
                candidate = len(deleted),deleted
                if best is None or candidate<best:
                    best = candidate
    return None if best is None else best[1]


def shortest(t,pairs):
    # Paths start at observation zero. Each edge pays for all skipped visits.
    best = None
    for i,j in pairs:
        for target in (False,True):
            costs = [0]+[inf]*(len(t)-1)
            for end in range(1,len(t)):
                for start in range(end):
                    if start<i<end or start<j<end:
                        continue
                    if end in (i,j) and (t[end]>t[start])!=target:
                        continue
                    costs[end] = min(costs[end],costs[start]+end-start-1)
            if costs[-1]!=inf:
                best = costs[-1] if best is None else min(best,costs[-1])
    return best


def rescore(t,rows,deleted):
    # Traverse the retained sequence directly. Check equality with the
    # temperature-only limit for both the updated and saved flags.
    order = [k for k in range(len(t)) if k not in deleted]
    flags = [int(t[k]>t[order[h]]) for h,k in enumerate(order[1:])]
    old = [int(t[k]>t[k-1]) for k in order[1:]]
    box = [rows[k] for k in order[1:]]
    ts = [t[k] for k in order[1:]]
    pairs = requirements(box,ts)
    def compute(f):
        for r,i,j,k in pairs:
            if f[i]==f[j]:
                verify(box,ts,f,r,(i,j,k))
                return r
        verify(box,ts,f,F(0),None)
        return F(0)
    return compute([0]*len(ts)),compute(flags),compute(old)


def study(t,rows):
    if len(t)!=len(rows) or len(t)<3:
        raise ValueError('need context, internal observation and final visit')
    B,A,old = rescore(t,rows,())
    assert A==old<=B
    pairs = {(i+1,j+1) for r,i,j,k in requirements(rows[1:],t[1:]) if r==B}
    full = retained(t,())
    assert (B==0 or matches(pairs,full))==(A==B)
    totals = [0,0,0]
    for d in range(1,len(t)-1):
        saved = {k:v for k,v in full.items() if k!=d}
        updated = retained(t,(d,))
        flags = [B==0 or any(d not in pair for pair in pairs),
                 B==0 or matches(pairs,updated), B==0 or matches(pairs,saved)]
        b,a,o = rescore(t,rows,(d,))
        assert a<=b<=B and o<=min(A,b)
        assert flags==[b==B,a==B,o==B]
        totals = [n+yes for n,yes in zip(totals,flags)]
    witness = () if B==0 else first_witness(t,pairs)
    assert witness==block(t,rows)
    minimum = None if witness is None else len(witness)
    assert minimum==(0 if B==0 else shortest(t,pairs))
    if witness is not None:
        assert rescore(t,rows,witness)[:2]==(B,B)
    return B,A,tuple(totals),witness


def summary(witness):
    if witness is None:
        return ('unreachable','-','-','-')
    lengths = []
    last = None
    for x in witness:
        if last is None or x!=last+1:
            lengths.append(0)
        lengths[-1] += 1
        last = x
    return len(witness),len(lengths),max(lengths,default=0),','.join(map(str,witness)) or '-'


def run(source):
    floors = {w[0]:F(int(w[3]),GRID) for w in (line.split() for line in
              (HERE/'floors.txt').read_text().splitlines()[1:]) if w[1]=='floor'}
    prior = {(w[0],w[1]):w[4:6] for w in (line.split() for line in
             (HERE/'trend.txt').read_text().splitlines()[1:])}
    print('file allowance singles retained updated saved minimum runs longest omission')
    for entry in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = entry.split()
        path = source/name
        rows = read(path,digest)
        temps = [F(r.split()[1]) for r in path.read_text(encoding='latin1').splitlines()[1:]]
        for tag,e in [('common',F(1,50)),('first',floors[name])]:
            b,a,counts,witness = study(temps,boxes(rows,'floor',e))
            assert prior[name,tag]==[str(b),str(a)]
            print(name,tag,len(rows)-2,*counts,*summary(witness))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Enable assertions and supply the six version 1 files')
    run(Path(sys.argv[1]))
