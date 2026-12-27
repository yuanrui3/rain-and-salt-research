"""Forward rounded arrays, reverse prefix tables and direct start queries."""
from bisect import bisect_left
from fractions import Fraction
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import quiet_cuts as q
from quiet_order import rows


def prefixes(b):
    if b:
        s = 1<<b
        back = []
        for g in (0,s):
            vals = [round((3*i+g)/4) for i in range(s+1)]
            assert all(x<=y for x,y in zip(vals,vals[1:]))
            table = {None:None}
            for j in range(1,s+1):
                k = bisect_left(vals,j)
                assert k==max(0,min(s+1,q.inverse(j,g)))
                # All input decisions agree by monotonicity and the two adjacent tests.
                assert (k==0 or vals[k-1]<j) and (k>s or vals[k]>=j)
                table[j] = k if 0<k<=s else None
            back.append(table)
        levels = [[s//2]]
        for _ in range(17):
            levels.append([f[x] for f in back for x in levels[-1]])
    else:
        levels = [[Fraction(1,2)]]
        for _ in range(17):
            levels.append([(4*x-g)/3 for g in (0,1) for x in levels[-1]])
        levels = [[x if 0<x<=1 else None for x in level] for level in levels]
    return levels


def compare_starts(b,i,keys):
    end = 1<<b
    starts = {0,end,*keys}
    if b:
        starts.update(y for x in keys for y in (x-1,x+1) if 0<=y<=end)
    else:
        base = sorted(starts)
        starts.update((Fraction(x)+y)/2 for x,y in zip(base,base[1:]))
    decisions = {}
    for x in starts:
        v = x if b else Fraction(x)
        readings = [2*v>=end]
        for c in format(i,'017b'):
            z = (3*v+int(c)*end)/4
            v = round(z) if b else z
            readings.append(2*v>=end)
        decisions[x] = readings
    for lo in starts:
        for hi in starts:
            if lo<=hi:
                hits = sum(x!=y for x,y in zip(decisions[lo],decisions[hi]))
                assert q.query(keys,lo,hi)==hits


class Oracle:
    def __call__(self,b,i,row,keys):
        if i==0:
            self.table = prefixes(b)
            self.ref = rows(b)
        assert len(row)==18 and all(x==self.table[t][i>>(17-t)] for t,x in enumerate(row))
        assert (len(keys),int(row[-1] is not None))==self.ref[i]
        if i%257==0 or i==131071:
            compare_starts(b,i,keys)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        q.report(Oracle())
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietCuts.md').read_text()
