"""Retrospective counterexample to carrying the sampled certificate between ticks."""
from decimal import Decimal as D
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/s) for s in ('forecast-branch','normal-geometry'))
from audit_branch import precise
from enclose import smooth
from restart_score import event,cell,scalar_codes
from effective_trace import symbol

M = 2**32-1


def observations(m,q,times):
    heat = Q(q,M)
    rates = Q(1943+1100*m,8500),Q(41652,104650),Q(4,5)*smooth(Q(m,3))
    state = np.tile([float(heat),0.],(len(times),1))
    events = np.array([event(-m,float(t)) for t in times])
    fields = cell.advance(state,events,0)
    original = [scalar_codes(*row)[::2] for row in fields]
    independent = [(precise(rates,heat,t,0),precise(rates,heat,t,1)) for t in times]
    assert original==independent
    return np.array(original)


def verify():
    times = range(0,7201,10)
    for m in (2,3,4):
        d = observations(m,0,times)-observations(m,400000,times)
        # Both bytes are nonincreasing with heat. At most one unit of total
        # drop rules out two canonical changes up through this grid point.
        assert d.min()>=0 and d.sum(axis=1).max()==1
    at = [D('4855.30')]
    symbols = [symbol(*observations(3,q,at)[0]) for q in (0,200000,400000)]
    assert symbols==[(189,25),(188,25),(188,24)]
    print('PASS 2163 tick pairs and three distinct states inside one sampled record')


if __name__=='__main__':
    verify()
