"""Exercise the complete channel comparison on constructed endpoints."""
from fractions import Fraction as Q
from math import sqrt,sin,cos
import numpy as np
from median_study import measure
from audit_minorities import audit
from weights_table import prepare,assign
from check_risk_report import parse
from test_risk_evaluation import text,histories

edges = [Q(0),Q(1,2),Q(1)]
cuts = [(Q(x,16),Q(x,16)) for x in (1,7,10,15)]
branches,weights,control,models = {},{},{},{}
for m,order in zip((2,3,4),[(0,1,0,1),(1,0,0,1),(1,0,1,0)],strict=True):
    steps,_ = histories(order)
    branches[m] = cuts,steps
    weights[m] = audit(edges,cuts,steps,[0,0])
    control[m] = weights[m][0]
    fields = {}
    for j in (0,1,2):
        a = j*m/10
        fields[j] = np.array([(cos(a),sin(a),0.)]*16),np.full(16,a)
    models[m] = (fields,{k:(u.copy(),v.copy()) for k,(u,v) in fields.items()})
words,raw,eps = prepare(edges,branches)
events = assign(edges,words,raw)
costs = {b:8868+len(v) for b,v in raw.items()}
_,n,_,r,_ = parse(text)
for normal,rows in ((True,n),(False,r)):
    prior,results,choices = measure(models,events,weights,control,normal,eps,costs,rows)
    assert choices['One heat']=='no'
    for m in (2,3,4,'All'):
        assert results[m]==prior[m]['One heat']
    for m in (2,3,4):
        expected = 2*sin(m/20) if normal else m/10
        assert abs(results[m][0]-expected)<1e-14
        assert abs(sqrt(results[m][1])-expected*sqrt(5/(16*721)))<1e-14
models[4][1][1][1][0] += .1
try:
    measure(models,events,weights,control,False,eps,costs,r)
except (AssertionError,ArithmeticError):
    pass
else:
    raise AssertionError('Second evaluator corruption accepted')
print('PASS two channels across three forecasts and altered second evaluator')
