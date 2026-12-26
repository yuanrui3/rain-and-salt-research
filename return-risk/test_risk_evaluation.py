from fractions import Fraction as Q
from math import cos,sin,sqrt
import numpy as np
from risk_evaluation import channel,physical_weights
from weights_table import assign,prepare
from risk_report import report


def histories(order):
    state = [0,0]
    rows = [[(0,0)],[(0,0)]]
    steps = []
    for j,k in enumerate(order,1):
        steps.append([(k,state[k],state[k]+1)])
        state[k] += 1
        rows[k].append((j,state[k]))
    return steps,rows


def toy():
    cuts = [(Q(x,16),Q(x,16)) for x in (1,7,10,15)]
    edges = [Q(0),Q(1,2),Q(1)]
    physical = [(Q(1,2),Q(1,4)),(Q(1),Q(3,4))]
    branches = {}
    weights = {}
    for m,order in zip((2,3,4),[(0,1,0,1),(1,0,0,1),(1,0,1,0)],strict=True):
        steps,rows = histories(order)
        branches[m] = cuts,steps
        weights[m] = physical_weights(cuts,steps,physical,rows)
        assert sum(weights[m].values())==Q(5,16)
    words,data,eps = prepare(edges,branches)
    assert len(words)==12
    costs = {b:8868+len(v) for b,v in data.items()}
    assigned = assign(edges,words,data)
    results = []
    for normal in (True,False):
        fields = {}
        for m in branches:
            fields[m] = {}
            for j in (0,1,2):
                theta = j*m/10
                field = [(cos(theta),sin(theta),0.)] if normal else [theta]
                fields[m][j] = np.asarray(field*16)
        result = channel(fields,assigned,weights,normal,eps,costs)
        for m in branches:
            gap = 2*sin(m/20) if normal else m/10
            mid = 2*sin(m/40) if normal else m/20
            branch = result[0][m]
            assert abs(branch['Midpoint'][1]-2*mid**2/721)<1e-15
            assert abs(branch['One heat'][1]-gap**2*5/(16*721))<1e-15
        results.append(result)
    return len(words),costs,eps,results


text = report(*toy())
assert '| Bit 1 | 2 | 8,870 | yes |' in text
assert text.count('| All |')==14 and text.count('## ')==2
assert text.count('Smallest qualifying width')==2
print('PASS three forecast orders, integrated single-state control and display RMS')

# At zero only, the first representative crosses one transition. Other
# records jump straight to the final value. This pair has no heat mass.
from integrate import fixed
cuts = [(Q(1,3),Q(1,3)),(Q(2,3),Q(2,3))]
steps,history = histories((0,0))
w = physical_weights(cuts,steps,[(Q(0),Q(1,2)),(Q(1),Q(1))],history)
assert w=={(0,1):Q(0),(0,2):Q(1,3),(1,2):Q(1,3)}
fields = {k:np.array([v]) for k,v in enumerate((0.,1.,.5))}
x,e = fixed(fields,w,False,2)
assert x==1 and abs(e-1/12)<1e-14
print('PASS singleton peak included with zero mean weight')
