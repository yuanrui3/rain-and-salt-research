"""Verify observable classes with backward cuts, suffixes and interval checks."""
from bisect import bisect_left,bisect_right
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from struct import pack
from test_quiet_cuts import prefixes
from quiet_future import report


def backward(b,levels):
    s = 1<<b
    forward = [[round((3*x+g)/4) for x in range(s+1)] for g in (0,s)]
    seen = {s//2:()}
    rows = []
    while True:
        limits = sorted(seen)
        assert [bisect_right(limits,i) for i in range(s+1)]==levels[len(rows)]
        rows.append(limits)
        new = {}
        for edge,path in seen.items():
            for g,table in enumerate(forward):
                k = bisect_left(table,edge)
                if 0<k<=s and k not in seen:
                    new[k] = (g,)+path
        if not new:
            break
        seen.update(new)
    assert len(rows)==len(levels)
    # Adjacent states first separated at the last refinement.
    for k in set(rows[-1])-set(rows[-2]):
        x,y = k-1,k
        assert len(seen[k])==len(rows)-1
        for g in seen[k]:
            assert (2*x>=s)==(2*y>=s)
            x,y = forward[g][x],forward[g][y]
        assert 2*x<s<=2*y
    return rows


class Oracle:
    def __init__(self):
        self.lines = []

    def __call__(self,b,i,levels,keys,f,desc):
        if i==0:
            self.bounds = backward(b,levels)
            self.cuts = prefixes(b)
            last = len(levels)-1
            assert sorted(desc)==sorted({0,1,2,min(4,last),min(8,last),last})
            self.counts = {t:(set(),set()) for t in desc}
        past = [row[i>>(17-j)] for j,row in enumerate(self.cuts)]
        history = sorted(x for x in past if x is not None)
        assert tuple(history)==keys
        history_bytes = pack('>19H',len(history),*history,*([0]*(18-len(history))))
        lo,edges = f
        assert all(x<y for x,y in zip(edges,edges[1:]))
        # Each original state plateau has a constant future class. Rebuild the
        # complete map as run lengths indexed by that class, merging neighbors.
        for t,(first,jumps) in desc.items():
            assert all(x<y for x,y in zip(jumps,jumps[1:]))
            assert set(jumps)<=set(edges)
            runs = []
            start = 0
            for j,end in enumerate((*edges,(1<<b)+1)):
                value = bisect_right(self.bounds[t],lo+j)
                assert value==first+bisect_right(jumps,start)==first+bisect_right(jumps,end-1)
                if runs and runs[-1][0]==value:
                    runs[-1][1] += end-start
                else:
                    runs.append([value,end-start])
                start = end
            code = pack('>H',runs[0][0])+pack('>'+str(len(runs))+'H',*(n for _,n in runs))
            single,joint = self.counts[t]
            single.add(code)
            joint.add(history_bytes+code)
        if i==131071:
            for t,(a,c) in self.counts.items():
                result = [b,t,len(levels)-1,len(self.bounds[t])+1,len(a),len(c)]
                result.extend(min(k for k in range(18) if 2**k>=len(v)) for v in (a,c))
                self.lines.append(' '.join(map(str,result)))
            del self.counts,self.bounds,self.cuts


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check = Oracle()
    out = StringIO()
    with redirect_stdout(out):
        report(check)
    assert out.getvalue().splitlines()==check.lines
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietFuture.md').read_text()
