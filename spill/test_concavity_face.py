"""Post hoc equality set. Read both byte paths directly, without the score writer."""
from fractions import Fraction as F

from concavity_audit import accumulate
from ranking_inputs import recover


def rows(inputs, key, path, omit):
    _,f,m = inputs[key][path]
    return [(tuple(map(F,x)),tuple(map(F,y))) for i,(x,y) in enumerate(zip(f,m,strict=True))
            if not (omit and i == 30)]


def contrast(arm,t):
    out = []
    for f,m in arm:
        assert m[:2] == m[2:]
        def law(x):
            return F(33,50)*x - F(12,25)*max(0,x-t)
        wet = m[0]*(law(f[2])-law(f[0]))
        dry = m[1]*(law(f[3])-law(f[1]))
        out.append(wet-dry)
    return out


def check():
    inputs = recover()
    for omit in (False,True):
        for path in (0,1):
            arms = [rows(inputs,key,path,omit) for key in ('main','both')]
            axis,k = accumulate(arms)
            assert axis[:5] == [F(i/255) for i in range(5)]
            energies = []
            for arm in arms:
                # Compare only moving cells with a nonzero fixed mask.
                active = [min(f[i],f[i+2]) for f,m in arm for i in (0,1)
                          if m[i] and f[i] != f[i+2]]
                assert active and min(active) >= axis[4]
                base = contrast(arm,F(0))
                assert all(contrast(arm,t) == base for t in axis[1:5])
                energies.append(sum(x*x for x in base)/len(base))
            q = energies[1]-energies[0]
            assert q > 0
            for i,row in enumerate(k):
                for j,value in enumerate(row):
                    if i < 5 and j < 5:
                        assert value == q
                    else:
                        assert value > q
    print('PASS exact minimizing face, mask cancellation and both paths for both subsets')


if __name__ == '__main__':
    check()
