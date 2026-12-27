"""Independent endpoint and inverse tables for every final map."""
from bisect import bisect_left
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from quiet_continue import report
from test_quiet_cuts import prefixes
from collections import Counter,defaultdict


class Check:
    def __call__(self,b,i,f,out):
        if i==0:
            self.levels = prefixes(b)
            self.classes = defaultdict(list)
            self.ids = {}
        word = format(i,'017b')
        if b:
            s = 1<<b
            if i==0:
                self.forward = {c:[round((3*x+int(c)*s)/4) for x in range(s+1)] for c in '01'}
                self.pull = {c:[bisect_left(arr,j) for j in range(s+1)]
                             for c,arr in self.forward.items()}
            lo,hi = 0,s
            for c in word:
                a = self.forward[c]
                lo,hi = a[lo],a[hi]
            start,jumps = f
            assert start==lo and hi-lo==len(jumps)
            pre = list(range(lo+1,hi+1))
            for c in reversed(word):
                table = self.pull[c]
                pre = [table[x] for x in pre]
            assert tuple(pre)==jumps
            assert tuple(a[lo]<s//2<=a[hi] for a in self.forward.values())==out
        else:
            # Centered at the midpoint with denominator 4**t in half intervals.
            lo,hi = -1,1
            for j,c in enumerate(word):
                delta = (1 if c=='1' else -1)*4**j
                lo,hi = 3*lo+delta,3*hi+delta
            assert f==(sum(int(c)*3**(16-j)*4**j for j,c in enumerate(word)),())
            assert (lo,hi)==(2*f[0]-4**17,2*(f[0]+3**17)-4**17)
            assert tuple(3*lo+d<0<=3*hi+d for d in (-4**17,4**17))==out

        cuts = [level[i>>(17-t)] for t,level in enumerate(self.levels)]
        key = frozenset(Counter(x for x in cuts if x is not None).items())
        self.classes[key].append((i,self.ids.setdefault(f,len(self.ids)),*out))
        if i==131071:
            self.finish(b)

    def finish(self,b):
        groups = self.classes.values()
        joint = sum(len(set(r[1] for r in g)) for g in groups)
        bits = next(k for k in range(18) if 1<<k>=joint)
        varied = [sum(len(g) for g in groups if min(r[j] for r in g)!=max(r[j] for r in g))
                  for j in range(1,4)]
        self.lines.append(' '.join(map(str,[b,len(self.ids),joint,varied[0],bits,*varied[1:]])))
        for j in (2,3):
            pairs = []
            for g in groups:
                first = [min((r[0] for r in g if r[j]==h),default=None) for h in (False,True)]
                if None not in first:
                    pairs.append(sorted(first))
            result = ' '.join(format(i,'017b') for i in min(pairs)) if pairs else 'none'
            self.lines.append(str(j-2)+' '+result)
        del self.levels,self.classes,self.ids

    def __init__(self):
        self.lines = []


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        check = Check()
        report(check)
    assert out.getvalue().splitlines()==check.lines
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietContinue.md').read_text()
