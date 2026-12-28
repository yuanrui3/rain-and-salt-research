"""Compare membership of extremizing quota sets, without assuming equality."""
from itertools import product
from fractions import Fraction as F
from sweep_replay import dp,HERE,read


def ends(rows,folds):
    parts = [dp([v for v,j in zip(rows,folds) if j==k]) for k in range(4)]
    limits = sum(map(min,rows)),sum(map(max,rows))
    return {m:tuple(abs(limits[j]-sum(part[q][j] for part,q in zip(parts,m))) for j in (0,1))
            for m in product(*parts) if all(sum(col)==41 for col in zip(*m))}


def study():
    for key,x,f in read((HERE/'sweep-costs.txt').read_bytes()):
        scale = max(v.as_integer_ratio()[1] for row in x for v in row)
        unit = 10**(18 if key[-1]=='error' else 21)
        exact = ends([[int(F(v)*scale) for v in row] for row in x],f)
        rounded = ends([[round(F(v)*unit) for v in row] for row in x],f)
        assert exact.keys()==rounded.keys() and len(rounded)==48
        for i,side in enumerate(('low','high')):
            a = {k for k in exact if exact[k][i]==0}
            b = {k for k in rounded if rounded[k][i]==0}
            assert a<=b
            gaps = [F(exact[k][i],164*scale) for k in b-a]
            yield (*key,side,len(a),len(b),len(gaps),min(gaps,default=0),max(gaps,default=0))


if __name__=='__main__':
    print('input control metric end binary rounded added smallest_mean_shortfall largest_mean_shortfall')
    for row in study():
        print(*row)
