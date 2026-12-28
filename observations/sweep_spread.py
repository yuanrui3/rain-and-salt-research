"""Without-replacement dispersion for a fixed balanced measurement design."""
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
from math import sqrt
import runpy
import numpy as np
from balanced_sweep import losses, dependencies, recovered, audit, ORDERS
from cross_clock_core import ARMS, continue_all, light_bank
from sweep_assignment import interval

HERE = Path(__file__).resolve().parent
PLAN = '5b75a98530d6d858b8077fb820611fc829bf6ef7a7eae4470ffebda73ff1ff57'


def moments(x):
    n,m = x.shape
    assert n>=4 and n%4==0 and m==4 and np.isfinite(x).all()
    mean = x.mean()
    r = x-x.mean(axis=1,keepdims=True)-x.mean(axis=0,keepdims=True)+mean
    var = np.mean(r*r)/(n-1)
    # Distinct ordered rows. Joint probabilities differ for equal and unequal labels.
    joint = np.full((4,4),n/4)
    joint -= np.eye(4)
    joint /= 4*(n-1)
    pairs = x@joint@x.T
    np.fill_diagonal(pairs,0.)
    independent = (pairs.sum()+(x*x).sum()/4)/n**2-mean**2
    assert abs(independent-var)<=1e-10*np.mean(x*x)+1e-35
    return mean,var


def bound(mean,var,positive_support):
    assert mean>0 and var>=0
    return 0. if positive_support else var/(var+mean**2)


def main():
    assert __debug__ and sha256((HERE/'SweepSpreadPlan.md').read_bytes()).hexdigest()==PLAN
    scores = audit((HERE/'cross-clock.txt').read_text().splitlines())
    archive = (HERE/'balanced-sweep.txt').read_text().splitlines()[1:]
    original = {tuple(r[:3]):float(r[4]) for r in map(str.split,archive)}
    packing = dependencies()
    weather,gate,ref,states = recovered(packing)
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    advance,material = packing.audit.POND.advance,packing.audit.SURFACE.material
    truth = light_bank(continue_all(ref,weather,advance),gate,material,shade,'byte','reference')[2]
    target = truth[:,0]-truth[:,1]
    inputs = {a:continue_all(states[a],weather,advance) for a in ARMS}
    print('frost control metric expectation standard_deviation moment_bound support_adjusted')
    for p in ('byte','raw'):
        values = {}
        for a in ARMS:
            bank = light_bank(inputs[a],np.tile(gate,(1,2)),material,shade,p,'neural')
            values[a] = losses(bank,target,{k:scores[p,a,k] for k in ORDERS})
        for a in ('main','scaled','coarse'):
            for i,(loss,d) in enumerate([('error',18),('squared_drift',21)]):
                x = values['both'][i]-values[a][i]
                mu,v = moments(x)
                assert abs(mu-original[p,a,loss])<=(1e-16 if i==0 else 1e-19)
                low,_ = interval(x,10**d)
                positive = low>Fraction(1,2*10**d)
                print(p,a,loss,f'{mu:.12e}',f'{sqrt(v):.12e}',f'{bound(mu,v,False):.12e}',
                      f'{bound(mu,v,positive):.12e}')


if __name__=='__main__':
    main()
