"""Mix a single set of lamps across every site, schedule and history."""
from contextlib import redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from math import lcm, sqrt
from pathlib import Path
import numpy as np

from faces import evaluate, extrema
from determinant import audit
import storm
from verify_storm import parse

HERE = Path(__file__).resolve().parent
SETS = {'plane':tuple(range(2,9)), 'outside':(9,10,12),
        'plane_full':tuple(range(1,9)), 'outside_full':(9,10,11,12)}
UNIT = 1<<128


def exact(array):
    def to_int(x):
        v = float(x)*UNIT
        assert v.is_integer()
        return int(v)
    return np.array([to_int(x) for x in array.flat],dtype=object).reshape(array.shape)


def gram(rows):
    x = rows.reshape(-1,12)
    matrix = x.T@x
    assert np.array_equal(matrix,matrix.T)
    return [[Q(int(v),len(x)*UNIT**2) for v in row] for row in matrix]


def contrasts(y,ref):
    early = y[:,0]-y[:,1]
    late = y[:,2]-y[:,3]
    target = ref[:,0]-ref[:,1]
    return late-early,np.stack((early-target,late-target),axis=1)


def direct(y,ref,weights):
    # Mix each endpoint before forming the weather order effect.
    d = lcm(*(w.denominator for w in weights))
    w = np.array([int(d*a) for a in weights],dtype=object)
    assert all(v>=0 for v in w) and sum(w)==d
    mixed = y@w
    true = ref@w
    drift = (mixed[:,2]-mixed[:,0])-(mixed[:,3]-mixed[:,1])
    residual = mixed.reshape(164,2,2,16)-true[:,None]
    error = residual[:,:,0]-residual[:,:,1]
    def mean_square(x):
        return Q(int((x*x).sum()),x.size*(UNIT*d)**2)
    return mean_square(drift),mean_square(error)


def recover():
    handle = StringIO()
    with redirect_stdout(handle):
        storm.run()
    original = (HERE/'storm.txt').read_text()
    storm.audit.compare_lines(handle.getvalue(),original,'area-average/storm.txt')
    scores = parse(original)
    truth,inputs = storm.recovered()
    ref = exact(storm.illuminate(truth)[0])
    arrays = [exact(storm.illuminate(inputs[name][0])[0]) for name in ('main','both')]
    vectors = [contrasts(y,ref) for y in arrays]
    increases = []
    for lamp in range(12):
        for name,pair in zip(('main','both'),vectors):
            row = scores['packed','all',name,'resolved',str(lamp+1)]
            for x,v in zip(pair,row[:2]):
                column = x[...,lamp]
                rms = sqrt(Q(int((column*column).sum()),column.size*UNIT**2))
                assert abs(rms-float(v))<=1e-12
            if name=='main':
                old = row[0]
            else:
                change = float(row[0]-old)
                assert abs(change)>1e-9
                if change>0:
                    increases.append(lamp+1)
    assert tuple(increases)==SETS['plane']+SETS['outside']
    return ref,arrays,[[gram(v) for v in pair] for pair in vectors]


def delta(g,h):
    return [[x-y for x,y in zip(a,b)] for a,b in zip(g,h)]


def inspect(weights,ref,arrays,tables):
    assert len(weights)==12 and sum(weights)==1 and min(weights)>=0
    direct_scores = [direct(y,ref,weights) for y in arrays]
    predicted = [tuple(evaluate(g,weights) for g in pair) for pair in tables]
    assert direct_scores==predicted
    return predicted


def report():
    ref,arrays,tables = recover()
    for k in range(12):
        w = tuple(Q(i==k) for i in range(12))
        assert inspect(w,ref,arrays,tables)==[tuple(g[k][k] for g in pair) for pair in tables]
    yield 'set lamps singular feasible lower_pure upper_pure'
    yield ('witness set mode weights gap separate_gap low_MS high_MS low_RMS high_RMS '
           'guard error_gap low_error_MS high_error_MS separate_low_MS separate_high_MS')
    for name,lamps in SETS.items():
        ids = [j-1 for j in lamps]
        full = delta(tables[1][0],tables[0][0])
        g = [[full[i][j] for j in ids] for i in ids]
        result = extrema(g)
        assert result==audit(g)
        low,high,s,k = result
        assert extrema([[-x for x in row] for row in g])==((-high[0],high[1]),(-low[0],low[1]),s,k)
        diag = [row[j] for j,row in enumerate(g)]
        yield ' '.join(map(str,(name,','.join(map(str,lamps)),s,k,min(diag),max(diag))))
        uniform = (Q(1,len(ids)),)*len(ids)
        for label,(gap,w) in zip(('min','max','uniform'),(low,high,(evaluate(g,uniform),uniform))):
            weights = tuple(dict(zip(ids,w)).get(i,Q(0)) for i in range(12))
            (a,b),(c,d) = inspect(weights,ref,arrays,tables)
            assert c-a==gap
            assert evaluate(delta(tables[1][1],tables[0][1]),weights)==d-b
            left,right = [sum(weights[i]*pair[0][i][i] for i in ids) for pair in tables]
            sep = sum(u*v for u,v in zip(diag,w))
            assert right-left==sep
            rms = sqrt(c)-sqrt(a)
            guard = 'tie' if abs(rms)<=1e-9 else 'up' if rms>0 else 'down'
            assert guard=='tie' or (rms>0)==(gap>0)
            yield ' '.join(map(str,('witness',name,label,','.join(map(str,w)),gap,sep,
                                   a,c,f'{sqrt(a):.12e}',f'{sqrt(c):.12e}',guard,
                                   d-b,b,d,left,right)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('\n'.join(report()))
