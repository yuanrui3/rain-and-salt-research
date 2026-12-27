"""Forward flow with a history flag and exhaustive three-step replay."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from quiet_goals import partition
from quiet_risk import report


class Flow:
    def __call__(self,d,t,start,totals,possible,peak,hit):
        s = 4096
        goals = [0,1024+d,2048+d,3072+d,s]
        if t==1:
            base = list(partition(s,[0,1024,2048,3072,s]))[-1]
            assert start==[x for x in range(1,s+1) if base[x-1]==base[x]]
            self.steps = [[round((3*i+g)/4) for i in range(s+1)] for g in goals]
            self.weights = {(i,False):1 for i in start}
            self.done = self.elapsed = 0
            self.levels = list(partition(s,goals))
        for _ in range(self.elapsed,t):
            self.done *= 5
            new = defaultdict(int)
            for (i,seen),mass in self.weights.items():
                for row in self.steps:
                    x,y = row[i-1],row[i]
                    if x==y:
                        if seen:
                            self.done += mass
                    else:
                        assert y==x+1
                        new[y,seen or y==2048] += mass
            self.weights = new
        self.elapsed = t
        yes = self.done+sum(m for (i,h),m in self.weights.items() if h)
        live = sum(m for (i,h),m in self.weights.items() if not h)
        assert totals==[yes,self.weights.get((2048,True),0),live]
        assert yes+live<=len(start)*5**t
        row = self.levels[min(t,len(self.levels)-1)]
        assert possible==sum(row[i]!=row[i-1] for i in start)
        if t<=3:
            best = 0
            for i in start:
                count = 0
                for path in product(self.steps,repeat=t):
                    a,b = i-1,i
                    for step in path:
                        a,b = step[a],step[b]
                        if a<2048<=b:
                            count += 1
                            break
                assert count==hit[i]
                best = max(best,count)
            assert peak==best


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        report(Flow())
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietRisk.md').read_text()
