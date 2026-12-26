"""Join two frozen partitions without allowing the target heat into a finite code."""
from fractions import Fraction as Q
from pathlib import Path
import sys
from weights_table import assign,prepare,BITS
from one_heat import local_substitutions,global_substitutions
from integrate import radius,compute,combine,crosscheck

ROOT = Path(__file__).resolve().parents[1]
sys.path.extend(str(ROOT/name) for name in ('shading-floor','endpoint-replay'))
from shade_analysis import reconstruct,restore,validate,evaluator,symbol
from endpoint_bytes import M,encode,decode
from split import construct
from direct_display import prepare as forward
from boundary_check import check_branch
from check_display_report import rows


def partitions(trajectories):
    records = restore(trajectories)
    assert all(e[0]==e[1] and q[0]==q[1] for e,q in records)
    physical = [(e[0],q[0]) for e,q in records]
    assert len(physical)==30723
    events = []
    for m,(cuts,steps,reached,histories) in enumerate(trajectories,2):
        for (lo,hi),changes in zip(cuts,steps,strict=True):
            events.append((lo,hi,[(m,k) for k,a,b in changes]))
    events.sort()
    assert len(events)==243031
    points,_ = construct([keys for lo,hi,keys in events],[int(lo*M) for lo,hi,_ in events],M)
    assert points==forward(events,M) and len(points)==2217
    buf = encode(points)
    assert len(buf)==8868
    splits = decode(buf)
    peaks = [check_branch(splits,cuts,steps,histories) for cuts,steps,reached,histories in trajectories]
    assert peaks==[82,88,90]
    return [Q(x,M) for x in (0,*splits,M)],physical


def physical_weights(cuts,steps,physical,histories):
    weights = local_substitutions(cuts,steps,physical)
    other = global_substitutions(cuts,steps,physical,[row[0][1] for row in histories])
    assert weights==other and sum(weights.values())<=2
    # Zero heat may have its own record. Include any unique substitutions
    # in the peak without giving that singleton positive integration mass.
    if physical[0][0]==0:
        from bisect import bisect_left,bisect_right
        h = physical[0][1]
        j = bisect_left(cuts,h,key=lambda t:t[0])
        assert j==bisect_left(cuts,h,key=lambda t:t[1])
        for row in histories:
            a = row[0][1]
            b = row[bisect_right(row,j,key=lambda item:item[0])-1][1]
            if a!=b:
                weights.setdefault((a,b),Q(0))
    return weights


def channel(fields,events,control,normal,eps,costs):
    forecasts = (2,3,4)
    caps = [radius(fields[m],events[m],normal) for m in forecasts]
    cap = max(caps)
    branch = {m:compute(fields[m],events[m],control[m],normal,cap) for m in forecasts}
    total,decisions,first = combine(list(branch.values()),cap,eps,normal,costs)
    branch['All'] = total
    return branch,decisions,first


def previous(result,normal):
    key = 'Normal chord' if normal else 'Roughness'
    text = (ROOT/'endpoint-replay/Results.md').read_text()
    for tag,r in zip((2,3,4,'All'),[line for line in rows(text)[:8] if line[0]==key],strict=True):
        assert r[1]==('All' if tag=='All' else str(-tag))
        for name,x in [('Midpoint',r[3]),('One heat',r[5])]:
            assert abs(result[tag][name][0]-float(x))<=1.5e-12


def run():
    trajectories = [reconstruct(m)[0] for m in (2,3,4)]
    edges,physical = partitions(trajectories)
    targets = {m:(t[0],t[1]) for m,t in enumerate(trajectories,2)}
    words,streams,eps = prepare(edges,targets)
    n = len(words)
    costs = {b:8868+len(streams[b]) for b in BITS}
    events = assign(edges,words,streams)
    del words,streams
    fields,control = {},{}
    for m,(cuts,steps,reached,histories) in enumerate(trajectories,2):
        fields[m] = validate(reached,symbol,evaluator)
        control[m] = physical_weights(cuts,steps,physical,histories)
    results = []
    for c in (0,1):
        paths = []
        for j in (0,1):
            data = {m:{k:v[c] for k,v in paths_for_m[j].items()} for m,paths_for_m in fields.items()}
            paths.append(channel(data,events,control,c==0,eps,costs))
        for key in (2,3,4,'All'):
            crosscheck(paths[0][0][key],paths[1][0][key])
        assert paths[0][1:]==paths[1][1:]
        previous(paths[0][0],c==0)
        results.append(paths[0])
    return n,costs,eps,results
