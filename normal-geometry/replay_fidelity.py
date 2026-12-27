"""Compare worst signed margins and normalized squared-score discrepancy."""
from fractions import Fraction
import numpy as np
from replay_guarantee import fixture,scores,patch,collect,encode

R = Fraction(134,1000)


def direct(x,y):
    e = y-x
    r = float(R)
    errors = abs(e.sum(axis=1))+r*abs(e).sum(axis=1)
    margins = y.sum(axis=1)-r*abs(y).sum(axis=1)
    for i in range(2):
        corners = [abs((1+s*r*np.sign(e[i]))@e[i]) for s in (-1,1)]
        assert abs(max(corners)-errors[i])<1e-11
        assert abs((1-r*np.sign(y[i]))@y[i]-margins[i])<1e-11
    return errors,margins


def exact(target,trial):
    errors,margins = [],[]
    for a,b in zip(zip(*target,strict=True),zip(*trial,strict=True),strict=True):
        d = sum(a)
        assert d>0
        e = [v-u for u,v in zip(a,b,strict=True)]
        errors.append((abs(sum(e))+R*sum(map(abs,e)))/d)
        margins.append((sum(b)-R*sum(map(abs,b)))/d)
    return errors,margins


def input_choice():
    rows = collect()
    data = [rows['own',k][0] for k in ('main','both')]
    x = np.column_stack([r[1] for r in data])
    z,_ = patch(encode(data,13,4),x,3,'add')
    q = np.floor(8191*x+.5)/8191
    def benefit(i):
        return sum(abs(Fraction(a)-Fraction(b))-abs(Fraction(a)-Fraction(c))
                   for a,b,c in zip(x[i],q[i],z[i],strict=True))
    gain = [benefit(i) for i in range(len(x))]
    np.testing.assert_allclose(list(map(float,gain)),(abs(x-q)-abs(x-z)).sum(axis=1),rtol=0,atol=1e-16)
    return gain.index(max(gain)),gain.count(max(gain))


def main():
    fields,_ = fixture()
    raw,(target,base,patches) = scores(fields)
    norm = raw/raw[0].sum(axis=1)[None,:,None]
    def assess(i):
        trial = base.copy()
        y = norm[1].copy()
        if i is not None:
            trial[i] = patches[i]
            y[:,i] = norm[2,:,i]
        err,marg = exact(target,trial)
        np.testing.assert_allclose(direct(norm[0],y),np.array([err,marg],float),atol=1e-11,rtol=0)
        return max(err),min(marg),err,marg
    ref = assess(None)
    choices = [assess(i) for i in range(164)]
    protected = [x for x in choices if x[1]>0]
    assert len(protected)==2
    print('protected improve_both protected_count',sum(all(a<b for a,b in zip(x[2],ref[2],strict=True))
                                                      for x in protected),len(protected))
    print('lower_error_unprotected',sum(x[0]<ref[0] and x[1]<=0 for x in choices))
    print('choice ties error margin error_N error_R margin_N margin_R')
    def show(label,ties,x):
        print(label,ties,*(f'{float(a):.10f}' for a in (x[0],x[1],*x[2],*x[3])))
    show('base',1,ref)
    for name,items,index,order in [('protected_min',protected,0,min),('protected_max',protected,0,max),
                                    ('min_error',choices,0,min),('max_margin',choices,1,max)]:
        best = order(items,key=lambda x:x[index])
        show(name,sum(x[index]==best[index] for x in items),best)
    i,ties = input_choice()
    show('input',ties,choices[i])


if __name__=='__main__':
    main()
