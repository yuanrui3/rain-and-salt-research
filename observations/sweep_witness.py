"""Two fixed assignment witnesses, each evaluated against every control."""
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
import runpy
import numpy as np
from cross_clock_core import ARMS, continue_all, light_bank, measure
from cross_clock_study import dependencies, recovered
from sweep_assignment import minimize
from balanced_sweep import ORDERS

HERE = Path(__file__).resolve().parent
PLAN = '77b0ef5b83f8fa80f871cf2676d9dc1e0d5f1e1eeee6154c1241638badcb5ce0'


def selected(bank,assignment):
    squares = []
    for i,k in enumerate(assignment):
        early,late = ORDERS[k]
        for lamp,t in enumerate((0,1,3,4)):
            u = t if early=='F' else 4-t
            v = t if late=='F' else 4-t
            x = bank[u,i,:2,:,lamp]
            y = bank[v,i,2:,:,lamp]
            squares.extend(((y[0]-x[0])-(y[1]-x[1]))**2)
    assert len(squares)==164*64
    return fsum(squares)/len(squares)


def main():
    assert __debug__ and sha256((HERE/'SweepWitnessPlan.md').read_bytes()).hexdigest()==PLAN
    packing = dependencies()
    weather,gate,_,states = recovered(packing)
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    banks,loss = {},{}
    for a in ARMS:
        steps = continue_all(states[a],weather,packing.audit.POND.advance)
        banks[a] = light_bank(steps,np.tile(gate,(1,2)),packing.audit.SURFACE.material,shade,'byte','neural')
        v = measure(banks[a])
        loss[a] = np.column_stack([np.mean((v[k][:,1]-v[k][:,0])**2,axis=(1,2)) for k in ORDERS])
    costs = [[round(Fraction.from_float(float(x))*10**21) for x in r] for r in loss['both']-loss['coarse']]
    row, = [s for s in (HERE/'balanced-sweep.txt').read_text().splitlines()
            if s.startswith('byte coarse squared_drift ')]
    print('choice FF RR FR RF main scaled coarse order_indices')
    for sign,name,col in ((1,'low',3),(-1,'high',5)):
        assignment,_,value = minimize([[sign*x for x in r] for r in costs])
        alt = {a:selected(banks[a],assignment) for a in ARMS}
        gaps = []
        for a in ('main','scaled','coarse'):
            gap = (loss['both']-loss[a])[np.arange(164),assignment].mean()
            checked = alt['both']-alt[a]
            assert abs(gap-checked)<=1e-18 and (gap>1e-18)==(checked>1e-18)
            assert (gap< -1e-18)==(checked< -1e-18)
            gaps.append(gap)
        assert abs(gaps[-1]-float(row.split()[col]))<=1e-18
        assert abs(gaps[-1]-sign*value/(164*10**21))<=1e-18
        print(name,*(assignment.count(i) for i in range(4)),*(f'{x:.12e}' for x in gaps),
              ''.join(map(str,assignment)))


if __name__=='__main__':
    main()
