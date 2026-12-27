"""Independent finite-state refinement and constructive full-interval check."""
from bisect import bisect_left
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from quiet_alignment import choices,report


def move(x,g):
    return round((3*x+g)/4)


def verify(goals,history):
    states = range(4097)
    if goals is not None:
        rows = [[move(x,g) for g in goals] for x in states]
        labels = [int(i>=2048) for i in states]
        for t,cuts in enumerate(history):
            assert cuts=={j for j in range(1,4097) if labels[j-1]!=labels[j]}
            ids = {}
            after = []
            for x,row in enumerate(rows):
                key = (labels[x],tuple(labels[v] for v in row))
                after.append(ids.setdefault(key,len(ids)))
            assert (labels==after)==(t==len(history)-1)
            labels = after
        return
    # With all goals, bracket every possible target by the extremal forward
    # values for the adjacent inputs. Find an actual integer goal by bisection.
    current = {2048:()}
    for t,cuts in enumerate(history):
        assert cuts==current.keys()
        valid = sorted(current)
        nxt = current.copy()
        for j in range(1,4097):
            pos = bisect_left(valid,move(j-1,0)+1)
            if pos==len(valid) or valid[pos]>move(j,4096):
                continue
            k = valid[pos]
            lo,hi = 0,4096
            while lo<hi:
                g = (lo+hi)//2
                if move(j,g)<k:
                    lo = g+1
                else:
                    hi = g
            assert move(j-1,lo)<k<=move(j,lo)
            assert 3*(j-1)+lo < 4*k-2+int(k%2!=0) <= 3*j+lo
            nxt.setdefault(j,(lo,)+current[k])
        assert (nxt==current)==(t==len(history)-1)
        current = nxt
    for j,path in current.items():
        a,b = j-1,j
        for g in path:
            a,b = move(a,g),move(b,g)
        assert a<2048<=b


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cases = list(choices())
    assert len(cases)==39
    assert len({tuple(row) for _,_,row in cases[9:36]})==27
    assert set(cases[-2][-1])==set().union(*(set(row) for _,_,row in cases[9:36]))
    assert set(cases[-3][-1])==set(cases[4][-1]+cases[5][-1])
    out = StringIO()
    with redirect_stdout(out):
        report(verify)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietAlignment.md').read_text()
