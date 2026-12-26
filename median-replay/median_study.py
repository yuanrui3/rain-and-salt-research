"""Compare one returned history to all previously declared controls."""
from fractions import Fraction as Q
from pathlib import Path
from math import sqrt
import sys
from median_loss import verify,decide,CHANNELS
from audit_minorities import audit,validate_midpoints
from minority import Ambiguous,records
from risk_evaluation import (reconstruct,partitions,prepare,BITS,assign,validate,symbol,
                             evaluator,physical_weights,channel,crosscheck,previous)
from check_risk_report import check,parse
from risk_report import label
from integrate import MODES
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'quantile-replay'))
from direct_query import observer,constants


def compare_prior(branch,rows):
    assert len(rows)==28
    for m in (2,3,4,'All'):
        tag = 'All' if m=='All' else str(-m)
        for name in MODES:
            (p,r), = [(float(x),float(y)) for t,k,x,y in rows if t==tag and k==label(name)]
            a,e = branch[m][name]
            if abs(a-p)>1e-12 or abs(sqrt(e)-r)>1e-12:
                raise ArithmeticError(('Prior measurement mismatch',tag,name))


def measure(paths,events,weights,control,normal,eps,costs,rows):
    outcomes = []
    for j in range(2):
        data = {m:{k:pair[int(not normal)] for k,pair in models[j].items()}
                for m,models in paths.items()}
        recap,_,_ = channel(data,events,control,normal,eps,costs)
        compare_prior(recap,rows)
        scores = {m:verify(data[m],events[m],weights[m],normal,recap[m]['Free'][1])
                  for m in (2,3,4)}
        scores['All'],choices = decide(scores,recap['All'],eps,normal)
        outcomes.append((recap,scores,choices))
    first,second = outcomes
    for m in (2,3,4,'All'):
        crosscheck(first[0][m],second[0][m])
    crosscheck(first[1],second[1])
    assert first[2]==second[2]
    return first


def run():
    prior = (ROOT/'return-risk/Results.md').read_text()
    check(prior)
    _,nr,_,rr,_ = parse(prior)
    groups = [reconstruct(m)[0] for m in (2,3,4)]
    edges,fine = partitions(groups)
    assert len(edges)==2219
    denominator = 2*(2**32-1)
    for l,(r,h) in zip(edges[:-1],records(edges),strict=True):
        assert (h*denominator).denominator==1 and l<h<r
    weights,control,fields = {},{},{}
    for m,(cuts,steps,reached,histories) in enumerate(groups,2):
        initial = [r[0][1] for r in histories]
        try:
            weights[m] = audit(edges,cuts,steps,initial)
        except Ambiguous as exc:
            i,k,lo,hi = exc.args[0]
            return None,(-m,i,10*k,lo,hi,edges[i],edges[i+1])
        observe = observer(constants(-m),range(0,7201,10))
        assert validate_midpoints(edges,cuts,steps,initial,lambda h:observe(h,None))==2218*721
        fields[m] = validate(reached,symbol,evaluator)
        control[m] = physical_weights(cuts,steps,fine,histories)
    targets = {m:(t[0],t[1]) for m,t in enumerate(groups,2)}
    words,raw,eps = prepare(edges,targets)
    assert len(words)==243031 and eps<Q(1,10**15)
    costs = {b:8868+len(raw[b]) for b in BITS}
    events = assign(edges,words,raw)
    del words,raw,groups,targets
    results = []
    for c,rows in enumerate((nr,rr)):
        values = measure(fields,events,weights,control,c==0,eps,costs,rows)
        previous(values[0],c==0)
        results.append(values)
    return results,None
