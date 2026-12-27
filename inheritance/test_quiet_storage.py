"""Build the graph by rational rounding, then find all strongly connected sets."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import quiet_storage as a


def check(p):
    size = 2**p
    trans = [[round(F(3*i+g,4)) for i in range(size+1)] for g in (0,size)]
    def apply(v,b):
        return tuple(trans[int(b)][i] for i in v)
    def split(v):
        return v[0]*2<size<=v[1]*2
    root = (0,size)
    pending = [(root,False)]
    entered,finish,rev = set(),[],defaultdict(list)
    while pending:
        v,done = pending.pop()
        if done:
            finish.append(v)
        elif v not in entered:
            entered.add(v)
            assert len(entered)<=500000
            pending.append((v,True))
            for b in (0,1):
                w = apply(v,b)
                if w[0]!=w[1]:
                    rev[w].append(v)
                    pending.append((w,False))
    todo = {v for v in entered if split(v)}
    ancestors = set(todo)
    while todo:
        for v in rev[todo.pop()]:
            if v not in ancestors:
                todo.add(v)
                ancestors.add(v)
    seen,cyclic = set(),set()
    for v in reversed(finish):
        if v in seen:
            continue
        comp = {v}
        todo = [v]
        while todo:
            for u in rev[todo.pop()]:
                if u not in seen and u not in comp:
                    comp.add(u)
                    todo.append(u)
        seen.update(comp)
        if len(comp)>1 or v in rev[v]:
            cyclic.update(comp)
    n,d,witnesses,late = a.classify(p)
    assert n==len(entered)==len(seen) and d==sum(map(split,entered))
    assert late==bool(cyclic & ancestors)
    recovered = set()
    for path,period in witnesses:
        v = root
        for b in path:
            v = apply(v,b)
        assert split(v) and period
        recovered.add(v)
        for _ in range(2):
            w = v
            for b in period:
                w = apply(w,b)
            assert w==v
    assert recovered=={v for v in cyclic if split(v)}
    assert len(recovered)==len(witnesses)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for p in (2,3,4,6,8,10,12):
        check(p)
    buf = StringIO()
    with redirect_stdout(buf):
        a.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietStorage.md').read_text()
