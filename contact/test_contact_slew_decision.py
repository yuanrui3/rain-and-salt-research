"""Independent open/closed interval propagation by last resolved time."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product
from contact_slew_decision import ROOT,records,boundary,label
from contact_bias_decision import decide


def intersect(one,two):
    l,r,a,b = one
    u,v,c,d = two
    lo,hi = max(l,u),min(r,v)
    left = (lo>l or a) and (lo>u or c)
    right = (hi<r or b) and (hi<v or d)
    if lo<hi or (lo==hi and left and right):
        return lo,hi,left,right


def merge(pieces):
    out = []
    for l,r,a,b in sorted(pieces,key=lambda z:(z[0],not z[2])):
        if not out or l>out[-1][1] or (l==out[-1][1] and not (a or out[-1][3])):
            out.append((l,r,a,b))
        else:
            u,v,c,d = out.pop()
            out.append((u,max(r,v),c,(b and r>=v) or (d and v>=r)))
    return out


def endings(y,group,r,s):
    # Multiply endpoints by the speed denominator. Intervals are still real.
    p,q = s.numerator,s.denominator
    b,e,h = (20-2*r)*q,2*r*q,10*q
    full = (-b,b,True,True)
    paths = {0:[full]}
    for t,z in enumerate(y):
        next_paths = defaultdict(list)
        z *= q
        if t<2:
            tests = [(False,(z-e,z+e,True,True))]
        else:
            tests = [(False,(z-h-e,z+h+e,True,True)),
                     (True,(-b,z-h+e,True,False)),(True,(z+h-e,b,False,True))]
        for last,pieces in paths.items():
            for l,u,a,d in pieces:
                allowed = full if t==6 and group=='reset' else intersect(full,(l-p,u+p,a,d))
                if allowed:
                    for resolved,region in tests:
                        piece = intersect(allowed,region)
                        if piece:
                            next_paths[t if resolved else last].append(piece)
        paths = {k:merge(v) for k,v in next_paths.items()}
    assert paths
    return {'never' if t==0 else 'censored' if t>=10 else str(t) for t in paths}


def check(y,group,r):
    rule = boundary(y,group,r)
    start,s,side = rule
    assert start==decide(y,group,r)
    points = {0,F(1,2),1,2,4,40}
    if s is not None:
        points.update([s/2,s,s+F(1,1000)])
    previous = set()
    for t in sorted(points):
        states = endings(y,group,r,t)
        assert previous<=states
        previous = states
        expected = next(iter(states)) if len(states)==1 else 'ambiguous'
        assert label(rule,t)==expected,(y,group,r,t,rule,states)
    return rule


assert len(merge([(0,1,True,False),(1,2,False,True)]))==2
assert merge([(0,1,True,False),(1,2,True,False)])==[(0,2,True,False)]
assert intersect((1,1,True,True),(1,2,False,True)) is None
case = [0]*13
case[5] = 11
assert check(case,'channel',0)==('5',F(1,4),'at')
assert check([0]*13,'channel',0)==('never',F(10,11),'above')
assert check([0]*10+[14,-14,0],'channel',1)==('censored',4,'at')
# Two ways to lose the label simultaneously. The closed endpoint wins.
case[5],case[9] = 12,6
assert check(case,'channel',0)==('5',F(1,2),'at')
rules = {}
curves = records()
lines = (ROOT/'contact-slew-decision.txt').read_text().splitlines()
for line,key in zip(lines[1:243],product(curves,['channel','reset'],range(11)),strict=True):
    name,group,r = key
    y = [v[0] for v in curves[name][1]['signed']]
    a,s,b = check(y,group,r)
    rules[key] = (a,s,b)
    assert line.split()==[name,group,str(r),a,'-' if s is None else str(s),b]
assert Counter(v[2] for v in rules.values())=={'above':28,'initial':192,'stable':22}
columns = ['never']+list(map(str,range(2,10)))+['censored','ambiguous']
assert lines[243].split()==['group','speed',*columns]
for line,(group,t) in zip(lines[244:],product(['channel','reset'],[0,F(1,2),1,2,4,40]),strict=True):
    counts = Counter(label(v,t) for (_,k,_),v in rules.items() if k==group)
    assert line.split()==[group,str(t),*[str(counts[c]) for c in columns]]
