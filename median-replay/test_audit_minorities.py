from random import Random
from fractions import Fraction as Q
from audit_minorities import audit,validate_midpoints

rng = Random(447)
total = 0
for trial in range(240):
    # Empty records, repeated state labels and simultaneous multi-site switches.
    edges = [Q(x,100) for x in [0,*sorted(rng.sample(range(1,100),trial%12)),100]]
    start = [rng.randrange(3) for _ in range(7)]
    cuts,steps = [],[]
    live = start.copy()
    for l,r in zip(edges,edges[1:]):
        groups = {}
        for k in rng.sample(range(7),rng.randrange(8)):
            p = rng.choice([1,3,7,9])
            value = (live[k]+rng.randrange(1,3))%3
            groups.setdefault(p,[]).append((k,live[k],value))
            live[k] = value
        for p,changes in sorted(groups.items()):
            center = l+(r-l)*Q(p,10)
            width = (r-l)/1000
            cuts.append((center-width,center+width))
            steps.append(changes)
    u,f = audit(edges,cuts,steps,start)
    assert sum(u.values())<=len(start)/2
    def observe(x):
        value = list(start)
        for (l,r),step in zip(cuts,steps,strict=True):
            if 2*x>l+r:
                for k,a,b in step:
                    value[k] = b
        return value
    total += validate_midpoints(edges,cuts,steps,start,observe)
    def wrong(x):
        z = observe(x)
        z[-1] = -1
        return z
    try:
        validate_midpoints(edges,cuts,steps,start,wrong)
    except ArithmeticError as e:
        assert e.args[0][:2]==(0,6)
    else:
        raise AssertionError('Bad midpoint accepted')
print('PASS 240 exact three-way integrations,',total,'coordinate checks and 240 bad returns')
