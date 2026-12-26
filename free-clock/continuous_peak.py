"""Evaluate a complete age path rather than a grid of observation times."""
from pathlib import Path
from decimal import Decimal as D,localcontext
import sys
from age_path import witness_heats
sys.path.append(str(Path(__file__).resolve().parents[1]/'endpoint-replay'))
from pair_radii import checked_sites


def peak(labels,fields,channel):
    first = None
    measured = 0.
    for j,(a,b) in enumerate(zip(labels,labels[1:])):
        scores = checked_sites(fields,a,b,channel)
        for site,(radius,left,right) in enumerate(scores):
            if first is None or radius>first[0]:
                first = radius,j,site,a,b
            measured = max(measured,left,right)
    if first is None:
        raise ValueError('No effective change')
    assert abs(first[0]-measured)<=1e-12
    return first


def verify(witness,indices,m,horizon,roots,delay,read):
    radius,j,site,a,b = witness
    with localcontext() as ctx:
        ctx.prec = 78
        low,high,time = witness_heats(m,roots,indices[j],horizon,delay)
        assert 0<low<high and high*m<1 and D(0)<time<D(horizon)
        assert read(low,time)==b and read(high,time)==a
        return low,high,time
