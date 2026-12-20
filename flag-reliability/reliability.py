"""Expected errors, advantage boundaries and pairing sensitivity on a fixed grid."""
import numpy as np

from curves import CASES, EPS, GRID, curves, direct, evaluate, questions, stats
from paired import BASES, mixed, prepare, weights

METRICS = ('endpoint','action','interaction','roughness','normal','sign')
HEADER = ('step baseline metric case constant linear quadratic comparator at_tenth '
          'first_loss changes ties min_boundary_gap fit_check')
QUESTION = ('step baseline metric independent_only_first count opposite_first count fit_check')


def checked(x,w,additive):
    coef = curves(x,w)
    points = np.r_[GRID,.1]
    values = evaluate(coef,points)
    alt = np.array([direct(x,w,p) for p in points]).T
    np.testing.assert_allclose(values,alt,atol=EPS,rtol=0)
    assert (values[3]<=values[:3]+EPS).all() and (values[4]>=values[:3]-EPS).all()
    if additive:
        assert np.max(abs(x[:,0]+x[:,3]-x[:,1]-x[:,2]))<=EPS
        assert np.ptp(values,axis=0).max()<=EPS
    return coef,values[:,:-1],alt[:,:-1],values[:,-1]


def classify(y,base):
    return np.where(y<base-EPS,-1,np.where(y>base+EPS,1,0))


def numeric(x):
    return format(float(x),'.16e')


def analyse(step,g,main,other):
    x,bases,signs = main
    alt,refs,others = other
    w = weights(g)
    changes = (signs!=others).sum(axis=1)
    detail,decisions = [],[]
    for i,metric in enumerate(METRICS):
        coef,values,manual,tenth = checked(x[:,i,:],w[:,i],i<2)
        alternate = evaluate(curves(alt[:,i,:],w[:,i]),GRID)
        for j,name in enumerate(BASES):
            base = w[:,i] @ bases[name][:,i]
            independent = w[:,i] @ refs[name][:,i]
            flags = classify(values,base)
            np.testing.assert_array_equal(flags,classify(manual,base))
            assert questions(values,base)==questions(manual,base)
            mismatch = not np.array_equal(flags,classify(alternate,independent))
            if metric=='sign' and (changes[:4].sum() or changes[j+4]):
                mismatch = True
            valid = 'unresolved' if mismatch else 'agree'
            for k,case in enumerate(CASES):
                boundary = min(np.min(abs(values[k]-(base+d))) for d in (-EPS,EPS))
                assert stats(values[k],base)==stats(manual[k],base)
                result = (step,name,metric,case,*map(numeric,coef[k]),numeric(base),
                          numeric(tenth[k]),*stats(values[k],base),numeric(boundary),valid)
                detail.append(' '.join(map(str,result)))
            q1,q2 = questions(values,base)
            decisions.append(' '.join(map(str,(step,name,metric,*q1,*q2,valid))))
    line = ' '.join(map(str,(step,*changes)))
    return detail,decisions,line


def run():
    g,packs = prepare()
    output,questions_out,differences = [HEADER],[QUESTION],['sign_changes 00 10 01 11 adaptive uniform']
    for step,pack in packs.items():
        rows,tests,diff = analyse(step,g,*mixed(pack,g))
        output.extend(rows)
        questions_out.extend(tests)
        differences.append(diff)
    return '\n'.join(output+questions_out+differences)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(run())
