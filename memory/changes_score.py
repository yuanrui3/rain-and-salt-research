"""Training-prefix driver for limited changes in the scalar frost code."""
from bisect import bisect_right
from changes import partition
from changes_audit import backward
from stable_score import load,ROOT
from stable import greedy


def metrics(nights,values,path):
    assert tuple(sorted(set(path)))==path and all(0<r<len(values) for r in path)
    cuts = [values[i] for i in path]
    jumps = []
    for a,b in nights:
        x,y = [[bisect_right(cuts,u) for u in h] for h in (a,b)]
        assert x[0]!=y[0] and x[1]!=y[1]
        jumps.extend((abs(x[0]-x[1]),abs(y[0]-y[1])))
    return (len(cuts),len(jumps)-jumps.count(0),
            sum(bool(x or y) for x,y in zip(jumps[::2],jumps[1::2],strict=True)),
            sum(jumps),max(jumps))


def checked(nights,budgets):
    values = sorted(set(v for pair in nights for row in pair for v in row))
    reference = backward(nights,budgets)
    for budget,item in partition(nights,budgets).items():
        if item is None:
            assert reference[budget] is None
            yield budget,None,()
            continue
        cost,path = item
        actual = metrics(nights,values,path)
        assert reference[budget]==(cost,len(path)) and actual[1]==cost
        assert budget is None or len(path)<=budget
        yield budget,actual,path


def run(nights):
    values = sorted(set(v for pair in nights for row in pair for v in row))
    spans = [tuple(sorted((a[j],b[j]))) for j in (0,1) for a,b in nights]
    path = tuple(values.index(x) for x in greedy(spans))
    baseline = metrics(nights,values,path)
    assert baseline[:3]==(28,26,26)
    yield 'budget cuts changes nights total_jump largest_jump cut_ranks'
    yield ' '.join(map(str,['earlier',*baseline,','.join(map(str,path))]))
    previous = 26
    for k,data,path in checked(nights,[27,28,29,30,31,None]):
        assert (data is None)==(k==27)
        if data is None:
            yield '27 infeasible'
        else:
            assert 0<data[1]<=previous
            previous = data[1]
            yield ' '.join(map(str,['free' if k is None else k,*data,','.join(map(str,path))]))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(*run(load(ROOT,512)[0]),sep='\n')
