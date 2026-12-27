"""Independent post-result sign check via quadratic Bernstein ordinates."""
from clip_delete import groups,direct

unit,data = groups()
lo,hi = unit//64,unit//60
nodes = sorted({lo,hi}|{x for block in data for _,row in block for x in row if lo<x<hi})
witness = {94,120,84,86,91}
assert len(nodes)>=2
# Evaluate the four clipped terms directly at the two ends and multiply
# them together for the middle Bernstein ordinate. No stationary points.
def controls(block,left,right):
    a=b=c=0
    for w,(u,v,x,y) in block:
        if not w:
            continue
        p = min(u,left)-min(v,left)-min(x,left)+min(y,left)
        q = min(u,right)-min(v,right)-min(x,right)+min(y,right)
        a+=w*p*p
        b+=w*p*q
        c+=w*q*q
    return a,b,c

lower = []
upper = []
for l,r in zip(nodes,nodes[1:]):
    for terms in zip(*(controls(block,l,r) for block in data)):
        lower.append(sum(terms)-sum(sorted([0,0,0,*terms],reverse=True)[:3]))
        upper.append(sum(t for i,t in enumerate(terms) if i not in witness))
assert min(lower)>0 and max(upper)<0
print(len(nodes)-1,min(lower)/unit**2,max(upper)/unit**2)
for g in (60,64):
    raw = sorted([direct(b,unit//g) for b in data],reverse=True)
    j = 4 if g==60 else 5
    assert sum(raw[j:])<0<sum(raw[j-1:])
    print(g,j)
