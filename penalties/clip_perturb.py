"""Conservative perturbation certificate on a fixed high-gain interval."""
from collections import Counter
from clip_delete import F,read,light,np,bounds,segments

N = 41984


def dataset():
    pred,ref = read()
    target = np.broadcast_to(light(ref,'float'),(164,2,2,16,33))[...,9:17]
    groups = []
    for k in ('both','main'):
        field = light(pred[k],'float')[...,9:17]
        data = np.concatenate([field,target],axis=2).transpose(0,1,3,4,2).reshape(N,4)
        groups.append(Counter(map(tuple,data.tolist())))
    unit = 15*max([64]+[v.as_integer_ratio()[1] for group in groups for row in group for v in row])
    arms = [[(n,tuple(int(F(x)*unit) for x in row)) for row,n in g.items()] for g in groups]
    assert all(sum(n for n,_ in g)==N for g in arms)
    return unit,arms


def capped(row,t):
    a,b,c,d = row
    return min(a,t)-min(b,t)-min(c,t)+min(d,t)


def panels(unit,arms):
    positive,negative = arms
    rows = positive+[(-n,row) for n,row in negative]
    lo,hi = unit//64,unit//60
    # A cell whose four components are already below the lowest ceiling
    # has constant error. Keep its multiplicity for the perturbation bound.
    constant,active = [],[]
    for g in arms:
        constant.append(sum(n*abs(capped(row,lo)) for n,row in g if max(row)<=lo))
        active.append([(n,row) for n,row in g if max(row)>lo])
    old = [[abs(capped(row,lo)) for n,row in g] for g in active]
    for left,right,p in segments(rows,lo,hi):
        sums = constant.copy()
        for i,g in enumerate(active):
            for j,(n,row) in enumerate(g):
                end = abs(capped(row,right))
                sums[i] += n*max(old[i][j],end)
                old[i][j] = end
        minimum = bounds(left,right,p)[0][0]
        yield F(minimum,unit**2),tuple(F(v,unit) for v in sums),F(unit,right),F(unit,left)


def loss(total,n,d):
    return 8*d*total+16*n*d*d


def report():
    unit,arms = dataset()
    parts = list(panels(unit,arms))
    print('intervals',len(parts))
    floor = min(p[0] for p in parts)
    global_totals = tuple(map(max,zip(*(p[1] for p in parts))))
    print('baseline minimum %.12e'%float(floor/N))
    for k in range(5,13):
        d = F(1,10**k)
        def cost(totals):
            return sum(loss(t,N,d) for t in totals)
        global_margin = (floor-cost(global_totals))/N
        margin,lo,hi = min(((v-cost(totals))/N,l,h) for v,totals,l,h in parts)
        assert margin>=global_margin
        print(k,'%.12e %.12e %.10f %.10f'%(margin,global_margin,lo,hi),
              int(margin>0),int(global_margin>0))


if __name__=='__main__':
    report()
