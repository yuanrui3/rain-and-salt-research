"""Independent scalar endpoint reduction and descending deletion checks."""
from itertools import combinations
from math import fsum
import event_influence as ei


def decisions(values):
    transitions = []
    for test in (lambda x:x<=1e-9,lambda x:x< -1e-9):
        selected = [i for i,x in enumerate(values) if test(x)]
        if selected:
            k = min(selected)
            assert not k or not test(values[k-1])
            assert test(values[k])
            transitions.append(k)
        else:
            transitions.append(None)
    return tuple(transitions)


def controls():
    for data in ([0],[0]*4,[3,2,1],[4,4,0,0],[-1,2,2,-1,0],[1e-9],[-1e-9]):
        expected = [min(fsum(row)/n for row in combinations(data,n))
                    for n in range(len(data),0,-1)]
        assert expected==ei.minima(data)
        assert decisions(expected)==ei.thresholds(expected)
    assert ei.thresholds([1e-9,-1e-9])==(0,None)


def row(v,curve,target,alternative,winner):
    def thickness(x):
        return max(-float(x[0]),0.)
    values = []
    for i in range(0,328,2):
        ref = thickness(target[i])-thickness(target[i+1])
        def error(pair):
            return fsum(abs(thickness(x[i])-thickness(x[i+1])-ref) for x in pair)/2
        values.append(error(alternative)-error(winner))
    assert max(abs(x-y) for x,y in zip(values,v,strict=True))<1e-12
    assert sum(x>1e-9 for x in values)==sum(v>ei.EPS)
    assert sum(x< -1e-9 for x in values)==sum(v< -ei.EPS)
    single = [fsum(values[:j]+values[j+1:])/163 for j in range(164)]
    assert abs(min(single)-curve[1])<1e-12
    total = fsum(values)
    largest = sorted(values,reverse=True)
    check = [(total-fsum(largest[:i]))/(164-i) for i in range(164)]
    assert max(abs(x-y) for x,y in zip(check,curve,strict=True))<1e-12
    assert decisions(check)==ei.thresholds(curve)
    assert all((x<=1e-9,x< -1e-9)==(y<=1e-9,y< -1e-9) for x,y in zip(check,curve))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    from contextlib import redirect_stdout
    from io import StringIO
    from pathlib import Path
    out = StringIO()
    with redirect_stdout(out):
        ei.run(row)
    text = Path(__file__).with_name('EventInfluence.md').read_text()
    lines = out.getvalue().splitlines()
    assert len(lines)==16
    for line in lines:
        f,c,w,a,n,t,l,k,r,x,y=line.split()
        assert k==r and int(n)+int(t)+int(l)==164
        label=('Continuous' if f=='0' else f+' s')+' / '+('1 h' if c=='3600' else '60 s')
        expected=f'| {label} | {w} vs {a} | {n} / {t} / {l} | {float(x):.6f} | {float(y):.6f} | {k} |'
        assert text.splitlines().count(expected)==1
    print(out.getvalue(),end='')
