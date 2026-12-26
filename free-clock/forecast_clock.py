"""Follow a translated frozen-age profile over every real return time."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
from age_path import age_path
from audit_windows import audit
from continuous_peak import peak,verify
from grid_windows import make_cap,greedy

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/name) for name in
                ('finite-save','normal-geometry','forecast-branch','heat-replay'))
from reconstruction import evaluator,symbol
from field_check import validate
from enclose import isolate,smooth
from audit_branch import precise
from restart_score import event,scalar_codes
from translated_cell import certify

M,H,BUDGET = 2**32-1,7200,45247


def decimal(x):
    return D(x.numerator)/x.denominator


def branch(m):
    a,b,d = Q(1943+1100*m,8500),Q(41652,104650),Q(4,5)*smooth(Q(m,3))
    rates = a,b,d
    _,roots = isolate(*rates)
    def delay(h):
        return 3600*(1+decimal(b*h/a)).ln()/decimal(b)
    def raw(h,t):
        return tuple(precise(rates,h,t,c) for c in (0,1))
    samples = []
    def read(age):
        # Independent wall-time checks skip samples outside the horizon.
        t = decimal(age)
        pair = raw(Q(0),t)
        samples.append((Q(0),t,pair))
        for h in (Q(1,8),Q(1,2),Q(1)):
            wall = t+delay(h)
            if wall<=H:
                assert raw(h,wall)==pair
                samples.append((h,wall,pair))
        return pair
    with localcontext() as ctx:
        ctx.prec = 78
        events,labels,history,indices = age_path(roots,H,symbol,read)
    certify(samples,lambda t:event(-m,t),rates,scalar_codes)
    paths = validate(history,symbol,evaluator)
    assert set(labels)==paths[0].keys()
    results = []
    for c,width in enumerate((3,1)):
        fields = [{key:v[c].reshape(16,width) for key,v in path.items()} for path in paths]
        w = peak(labels,fields,c)
        abt = verify(w,indices,M,H,roots,delay,lambda h,t:symbol(*raw(h,t)))
        results.append((w,events[w[1]],abt))
    return (a,b,events),results


def assess(branches,m=M,horizon=H,budget=BUDGET):
    caps = [make_cap(m,horizon,*data) for data in branches.values()]
    status,edges = greedy(m,caps,budget)
    first,blocked = audit(m,horizon,branches,edges,status,budget)
    if status=='fits':
        # Verify a direct binary encoding when the grid is uint32.
        if m==M:
            from endpoint_bytes import encode,decode
            data = encode(edges[1:-1])
            assert len(data)==4*(len(edges)-2) and list(decode(data))==edges[1:-1]
    return status,len(edges)-1,first,blocked


def evaluate():
    profiles,peaks = {},{}
    for m in (2,3,4):
        profiles[m],peaks[m] = branch(m)
    counts = {m:assess({m:v}) for m,v in profiles.items()}
    counts['All'] = assess(profiles)
    return counts,peaks
