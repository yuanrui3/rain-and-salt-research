"""Evaluate registered material bounds on an already selected integer table."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np
from extrema import strongest,decide,TOL
from audit_floor import reverse_support
from sweep_check import changed_segments,checked_peak

ROOT = Path(__file__).resolve().parents[1]
sys.path.extend(str(ROOT/folder) for folder in
                ('normal-geometry','grid-cover','forecast-branch','heat-replay'))
from reconstruction import reconstruct,evaluator,combine,symbol,TIMES,pack
from solve import solve
from storage_check import read,serialize
from layout import point
from audit_branch import precise
from witness_check import lower_witness,upper_witness
from field_check import validate

WIDTH = 32


def restore(trajectories):
    # Use the original path order, objective and tie rule.
    chains = [[(x,y,[k for k,_,_ in step])
               for (x,y),step in zip(cuts,steps,strict=True)]
              for cuts,steps,_,_ in trajectories]
    path,shared = combine(chains)
    assert not shared and len(path)==243031
    intervals = sorted(edge for cuts,_,_,_ in trajectories for edge in cuts)
    m = 2**WIDTH-1
    recovered = []
    def inspect(records,hit):
        if hit:
            raise ArithmeticError('An aligned transition invalidates the bound')
        data = serialize(records,WIDTH)
        assert len(data)==245780
        ends,reps = read(data,WIDTH)
        assert list(zip(ends,reps,strict=True))==records
        recovered.extend((point(Q(e,m)),point(Q(q,m))) for e,q in records)
    edge,hit,missing,count,reason = solve(path,(0,1,2),2,intervals,m,inspect)
    assert (edge,hit,missing,count,reason)==(30723,0,10,30723,None)
    assert len(recovered)==count
    return recovered


def support(rows,initial,final,groups,canonical):
    forward = [{s for _,s in row} for row in rows]
    backwards,start = reverse_support(final,groups,canonical)
    assert backwards==forward and start==list(map(tuple,initial))
    return forward


def compare(steps,rows,spans,allowed,fields):
    results = []
    for values in fields:
        half,lower = strongest(values,steps,allowed)
        upper = checked_peak(values,steps,rows,spans)
        decision = decide(half[0],lower[0],upper[0])
        results.append((half,lower,upper,decision))
    for a,b in zip(results[0][:3],results[1][:3],strict=True):
        assert abs(a[0]-b[0])<=TOL
    if results[0][3]!=results[1][3]:
        raise ArithmeticError('Decisions differ at tolerance')
    return results[0]


def run():
    trajectories,raw = zip(*(reconstruct(m) for m in (2,3,4)),strict=True)
    records = restore(trajectories)
    outputs = {}
    max_count = 0
    for m,((cuts,steps,reached,rows),data) in enumerate(zip(trajectories,raw,strict=True),2):
        rates,initial,groups,raw_intervals = data
        final = pack(rates,TIMES,[Q(1)])[0][0].tolist()
        allowed = support(rows,initial,final,groups,symbol)
        def read(h,k):
            return symbol(precise(rates,h,TIMES[k],0),precise(rates,h,TIMES[k],1))
        registered = validate(reached,symbol,evaluator)
        assert set().union(*allowed)==registered[0].keys()
        spans = list(changed_segments(cuts,steps,rows,records))
        max_count = max(max_count,max(len(d) for _,_,_,d in spans))
        for channel,width in enumerate((3,1)):
            fields = [{key:np.asarray(value[channel]).reshape(16,width)
                       for key,value in path.items()} for path in registered]
            result = compare(steps,rows,spans,allowed,fields)
            for i in (0,1):
                lower_witness(result[i],cuts,raw_intervals,groups,read,fields[0],i==0)
            upper_witness(result[2],cuts,records,read,fields[0])
            outputs[m,channel] = result
        del spans
    assert max_count==2
    return outputs
