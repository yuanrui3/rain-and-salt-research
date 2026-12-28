"""A slope sweep and direct rescoring of counterfactual reference assignments."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from reader_projection import (F,EPS,HERE,build,cases,direct,projected,graph,intervals,
                               bypair,output)

def sweep(rows):
    # Derivative jumps of |forecast - moving target| occur at forecast crossings.
    y=slope=F(0)
    events=defaultdict(F)
    for a,b,x,z in rows:
        d=z-x
        for p,weight in ((a,-1),(b,1)):
            y+=weight*abs(p-x)
            if d:
                slope+=weight*(abs(d) if x==p else (d if x>p else -d))
                knot=(p-x)/d
                if 0<knot<1:
                    events[knot]+=weight*2*abs(d)
    last=F(0)
    vertices=[(last,y/len(rows))]
    for t in sorted([*events,F(1)]):
        y+=(t-last)*slope
        vertices.append((t,y/len(rows)))
        slope+=events[t]
        last=t
    return vertices

def zones(vertices,eps):
    # Test every break point and each open cell between threshold crossings.
    pts={x for x,_ in vertices}
    for (x,y),(u,v) in zip(vertices,vertices[1:]):
        for limit in (-eps,eps):
            if min(y,v)<limit<max(y,v):
                pts.add(((v-limit)*x+(limit-y)*u)/(v-y))
    def inside(t):
        for (x,y),(u,v) in zip(vertices,vertices[1:]):
            if x<=t<=u:
                return abs((u-t)*y+(t-x)*v)<=eps*(u-x)
        raise AssertionError(t)
    result=[]
    for t in sorted(pts):
        if inside(t):
            if result and inside((t+last)/2):
                assert result[-1][1]==last
                result[-1]=(result[-1][0],t)
            else:
                result.append((t,t))
        last=t
    return result

def verify(rows):
    v=sweep(rows)
    assert v==graph(rows)
    for eps in (EPS,F(0)):
        assert intervals(v,eps)==zones(v,eps)
    for row in rows:
        assert projected(row)==direct(row,F(1))-direct(row,F(0))
    return v

def raw(targets,q):
    def value(state):
        return max(0.,-float(state[0]))
    def contrast(z,i,j):
        return F(value(z[i,j])-value(z[i,j+1]))
    result=[]
    for i in range(164):
        x=contrast(targets[10,10],i,0)
        y=contrast(targets[2,2],i,0)
        for j in (0,2):
            result.append((contrast(q['main'],i,j),contrast(q['both'],i,j),x,y))
    return result

def loss(rows,ids):
    total=F(0)
    for j,(a,b,x,y) in enumerate(rows):
        ref=y if j//2 in ids else x
        total+=abs(ref-b)-abs(ref-a)
    return total/328

def category(x):
    return 'higher' if x>EPS else 'lower' if x< -EPS else 'tie'

assert __debug__
zero=[(F(0),F(1))]
for vals in [[(0,1,0,0)],[(0,0,-1,1)],[(0,1,-1,2),(1,0,-1,2)],
             [(1,-1,-2,2)],[(1,2,2,0)],[(1,2,1,2)]]:
    verify([tuple(map(F,r)) for r in vals])
assert intervals(verify([tuple(map(F,r)) for r in [(0,1,-1,2),(1,0,-1,2)]]),0)==zero
assert intervals([(F(0),F(1)),(F(1,2),F(-1)),(F(1),F(1))],0)==[(F(1,4),)*2,(F(3,4),)*2]
assert intervals([(F(0),F(-1)),(F(1,3),F(0)),(F(2,3),F(0)),(F(1),F(1))],0)==[(F(1,3),F(2,3))]
assert intervals([(F(0),EPS),(F(1),EPS)],EPS)==zero
assert intervals([(F(0),EPS),(F(1),EPS)],0)==[]

args=build()[2:]
r=raw(*args)
assert r==cases(*args)
v=verify(r)
all_ids=set(range(164))
lo,hi=loss(r,set()),loss(r,all_ids)
assert v[0][1]==lo>EPS and v[-1][1]==hi< -EPS
old,new=bypair(r,0),bypair(r,1)
switch={i for i in all_ids if category(old[i])!=category(new[i])}
assert switch=={48} and old[48]>EPS and new[48]< -EPS
assert loss(r,switch)>EPS and loss(r,all_ids-switch)< -EPS
forward=[loss(r,{i}) for i in range(164)]
backward=[loss(r,all_ids-{i}) for i in range(164)]
assert all(value>EPS for value in forward)
assert [j+1 for j,value in enumerate(backward) if value>EPS]==[6]
assert all(abs(value)>EPS for value in backward)
assert all(forward[i]+backward[i]==lo+hi for i in all_ids)
for dt,expected in ((10,lo),(2,hi)):
    line,=[s for s in (HERE/'reader-reference-cross.txt').read_text().splitlines()
           if s.startswith(f'{dt} {dt} higher_minus_lower ')]
    assert abs(F(line.split()[3])-expected)<F(1,10**13)
with redirect_stdout(StringIO()) as buf:
    output(r)
for x,y in zip(buf.getvalue().splitlines(),(HERE/'reader-projection.txt').read_text().splitlines(),strict=True):
    for a,b in zip(x.split(),y.split(),strict=True):
        if 'e-' in a and a[0] in '-0123456789':
            assert isclose(float(a),float(b),rel_tol=1e-7,abs_tol=1e-13)
        else:
            assert a==b
