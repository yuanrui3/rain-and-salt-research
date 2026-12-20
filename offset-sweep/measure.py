"""Uniform common-offset sensitivity on fixed cross-fitted predictions."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import sys
import numpy as np

from scan import scan,sign
from test_offsets import snap,SCALE

PRIOR = Path(__file__).resolve().parents[1]/'penalties'
sys.path.insert(0,str(PRIOR))
import study
from threshold import variance,WEIGHTS

CHANNELS = ('input','rough','normal')
SETS = ('all','omit30')


def verify_moments(x,moment):
    # The earlier checker uses the opposite overall sign, immaterial to energy.
    for fit in range(2):
        total = F(0)
        for i,record in enumerate(x[fit]):
            values = [F(int(z),SCALE) for z in record]
            mean = sum(w*v for w,v in zip(WEIGHTS,values))
            second = mean**2+variance(values)
            assert second==F(int(moment[fit,i]),SCALE)
            if i!=30:
                total += second
        assert total==F(int(moment[fit].sum()-moment[fit,30]),SCALE)
        assert total+F(int(moment[fit,30]),SCALE)==F(int(moment[fit].sum()),SCALE)


def verify_half(scored):
    expected = {}
    for row in (PRIOR/'stages.txt').read_text(encoding='ascii').splitlines():
        tag,label,col,*rest = row.split()
        if tag=='rms' and col in ['byte_'+name for name in CHANNELS]:
            key = label,col[5:]
            assert key not in expected
            expected[key] = list(map(float,rest[:2]))
    for i,name in enumerate(SETS):
        for j,channel in enumerate(CHANNELS):
            np.testing.assert_allclose(scored[i,:,j],expected[name,channel],rtol=0,atol=1.e-10)


def inputs():
    with redirect_stdout(StringIO()):
        design,folds,ref,_,_ = study.inputs()
        predictions = study.crossfit(design,folds,ref)
    assert folds.shape==(164,) and folds[30]==3
    module = study.SURFACE
    q = np.stack([predictions[k] for k in ('main','both')])
    raw = .85*q[...,1]*module.smooth(module.mm(q)/1.6)
    x = np.array([snap(float(v)) for v in (255*raw).flat],dtype=np.int64).reshape(raw.shape)
    assert x.shape==(2,164,4)
    half = (x+SCALE//2)//SCALE
    actual = module.packed(q)[...,2]
    np.testing.assert_array_equal(half,actual)
    coverage = module.smooth((module.packed(ref)[...,0]/255.-.04)/.90)
    mask = np.broadcast_to(coverage[:,[0,1,0,1]],raw.shape)
    floor = x.ravel()//SCALE
    choices = floor[:,None]+np.arange(2)
    assert choices.max()<=255
    support = np.broadcast_to(mask.reshape(-1,1),choices.shape)
    banks = module.material(choices/255.,support,'neural')
    at_half = banks[np.arange(x.size),half.ravel()-floor]
    literal = module.material(actual/255.,mask,'neural')
    np.testing.assert_allclose(at_half,literal.reshape(x.size,16,4),atol=1.e-12,rtol=0)
    return x,banks


def evaluate():
    x,banks = inputs()
    bounds,results = [],[]
    for a,b,score,moment in scan(x,banks,30):
        assert a==(bounds[-1][1] if bounds else 0) and a<b<=SCALE
        bounds.append((a,b))
        results.append(score)
    assert b==SCALE
    verify_moments(x,moment)
    index, = [i for i,(a,b) in enumerate(bounds) if a<=SCALE//2<b]
    verify_half(results[index])
    scores = np.stack(results)
    differences = scores[:,:,1,:]-scores[:,:,0,:]
    return np.array(bounds),differences,index


def verdict(lengths,limit):
    positive,_,negative = lengths
    majority = 'majority' if positive-limit>SCALE//2 else 'no_majority_established'
    reversal = 'reversal' if negative>limit else 'no_reversal_established'
    return majority,reversal


def report(bounds,differences,index):
    widths = bounds[:,1]-bounds[:,0]
    assert widths.sum()==SCALE and min(widths)>0
    print('intervals',len(bounds),'scale',SCALE)
    print('subset channel half_up minimum maximum mean positive other negative bound majority reversal')
    def lengths(direction):
        return [int(widths[direction==label].sum()) for label in (1,0,-1)]
    for subset,name in enumerate(SETS):
        limit = 4*(164-subset)
        signs = sign(differences[:,subset,:])
        for j,channel in enumerate(CHANNELS):
            seq = differences[:,subset,j]
            mass = lengths(signs[:,j])
            values = [seq[index],min(seq),max(seq),np.average(seq,weights=widths)]
            print(name,channel,*(f'{x:.12e}' for x in values),*mass,limit,*verdict(mass,limit))
        direction = np.all(signs>0,axis=1).astype(int)-np.all(signs<0,axis=1).astype(int)
        mass = lengths(direction)
        print(name,'joint','NA NA NA NA',*mass,limit,*verdict(mass,limit))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*evaluate())
