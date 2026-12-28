from fractions import Fraction as F
from drift_order_steps import score, get_fields, HERE
from drift_order_form import matrix

arms = get_fields(True)[2]
keys, form = matrix(list(zip(*arms,strict=True)))
def check(f):
    v = [F(g)*f(x)/2 for g,x in keys]
    q = sum(c*v[i]*v[j] for (i,j),c in form.items())
    assert score(arms,f)==q
    return (q>0)-(q<0)

ramp = lambda x:F(x,255)
assert check(lambda x:F(0))==0 and check(ramp)==1
labels = []
totals = [F(0)]*len(keys)
for t in range(1,256):
    def step(x):
        return F(1) if x>t-1 else F(0)
    labels.append(check(step))
    for j,(g,x) in enumerate(keys):
        totals[j] += F(1,4)+F(g)*step(x)/2
assert all(total/255 == F(1,4)+F(g)*ramp(x)/2
           for total,(g,x) in zip(totals,keys,strict=True))
assert score(arms,ramp)>0
lines = ['zero 0 linear 1']
for s,n,t in [(-1,11,26),(0,225,1),(1,19,5)]:
    assert labels.count(s)==n and labels.index(s)==t-1
    lines.append(f'sign {s} count {n} first {t}')
    if s:
        def mix(x):
            return (ramp(x)+int(x>=t))/2
        assert mix(0)==0 and mix(255)==1
        assert all(mix(x)<mix(x+1) for x in range(255))
        assert check(mix)==s
        lines.append(f'mix {s} 1')
assert (HERE/'drift-order-steps.txt').read_text().splitlines()==lines
