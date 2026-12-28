"""Tight bounds for reassigning four lamp orders at fixed counts."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy
import numpy as np
from cross_clock_core import ARMS, continue_all, light_bank, measure
from cross_clock_study import dependencies, recovered
from sweep_geometry import audit
from sweep_assignment import interval, crossing

HERE = Path(__file__).resolve().parent
PLAN = '0561e890ee65e4ab99c2b52840999a98b4703bbea4da3c00a0e96c147f89d1cc'
ORDERS = ('FF','RR','FR','RF')


def losses(bank,target,old):
    by_order = measure(bank)
    errors,squares = [],[]
    for k in ORDERS:
        v = by_order[k]
        error = np.abs(v-target[:,None]).mean(axis=(1,2,3))
        square = ((v[:,0]-v[:,1])**2).mean(axis=(1,2))
        assert abs(np.sqrt(square.mean())-old[k][0])<=1e-12
        assert abs(error.mean()-old[k][1])<=1e-12
        errors.append(error)
        squares.append(square)
    e,s = np.array(errors).T,np.array(squares).T
    assert e.shape==s.shape==(164,4)
    assert np.max(abs(e[:,0]+e[:,1]-e[:,2]-e[:,3]))<=1e-12
    return e,s


def main():
    assert __debug__ and sha256((HERE/'BalancedSweepPlan.md').read_bytes()).hexdigest()==PLAN
    scores = audit((HERE/'cross-clock.txt').read_text().splitlines())
    packing = dependencies()
    weather,gate,ref,states = recovered(packing)
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    advance,material = packing.audit.POND.advance,packing.audit.SURFACE.material
    truth = light_bank(continue_all(ref,weather,advance),gate,material,shade,'byte','reference')[2]
    target = truth[:,0]-truth[:,1]
    inputs = {a:continue_all(states[a],weather,advance) for a in ARMS}
    print('frost control loss low uniform high crosses_zero')
    for p in ('byte','raw'):
        by_arm = {}
        for a in ARMS:
            bank = light_bank(inputs[a],np.tile(gate,(1,2)),material,shade,p,'neural')
            by_arm[a] = losses(bank,target,{k:scores[p,a,k] for k in ORDERS})
        for a in ('main','scaled','coarse'):
            for idx,(loss,d,t) in enumerate([('error',18,12),('squared_drift',21,18)]):
                rows = by_arm['both'][idx]-by_arm[a][idx]
                lo,hi = interval(rows,10**d)
                mu = rows.mean()
                assert float(lo)-1e-15<=mu<=float(hi)+1e-15
                label = crossing(lo,hi,10**d,Fraction(1,10**t))
                print(p,a,loss,f'{float(lo):.12e}',f'{mu:.12e}',f'{float(hi):.12e}',label)


if __name__=='__main__':
    main()
