"""Whole-pair score deletions on a closed interval of exposure gains."""
from collections import Counter
from clip_crossing import F,read,light,np,segments,direct,scan,value,sign


def groups():
    pred,ref = read()
    target = np.broadcast_to(light(ref,'float'),(164,2,2,16,33))[...,9:17]
    arms = {k:light(pred[k],'float')[...,9:17] for k in ('both','main')}
    unit = 15*max([64]+[float(v).as_integer_ratio()[1] for a in [target,*arms.values()] for v in a.flat])
    result = []
    for i in range(164):
        freq = Counter()
        for name,w in [('both',1),('main',-1)]:
            cells = np.concatenate([arms[name][i],target[i]],axis=1).transpose(0,2,3,1).reshape(-1,4)
            assert cells.shape==(256,4)
            for row in cells.tolist():
                freq[tuple(row)] += w
        result.append([(w,tuple(int(F(v)*unit) for v in row)) for row,w in freq.items()])
    return unit,result


def bounds(l,r,p):
    a,b,c = p
    pts = [(value(p,l),l),(value(p,r),r)]
    if a and min(2*a*l,2*a*r)<-b<max(2*a*l,2*a*r):
        t = F(-b,2*a)
        pts.append((value(p,t),t))
    return min(pts),max(pts)


def study(unit,groups):
    low,high = unit//64,unit//60
    assert low*64==high*60==unit
    rows = [row for group in groups for row in group]
    parts = list(segments(rows,low,high))
    each = [iter(segments(group,low,high)) for group in groups]
    current = [next(it) for it in each]
    mins,maxes = [None]*164,[None]*164
    endpoints = [[],[]]
    for l,r,p in parts:
        for i,it in enumerate(each):
            if current[i][1]==l:
                current[i] = next(it)
        assert all(a<=l<r<=b for a,b,_ in current)
        assert tuple(map(sum,zip(*(entry[2] for entry in current))))==p
        for i,(_,_,q) in enumerate(current):
            h = tuple(a-b for a,b in zip(p,q))
            mn,mx = bounds(l,r,h)
            if mins[i] is None or mn<mins[i]:
                mins[i] = mn
            if maxes[i] is None or mx>maxes[i]:
                maxes[i] = mx
            if l==low:
                endpoints[0].append(value(h,l))
            if r==high:
                endpoints[1].append(value(h,r))
    print('intervals',len(parts))
    for ceiling,results in zip((low,high),endpoints):
        direct_sums = [direct(g,ceiling) for g in groups]
        total = sum(direct_sums)
        assert results==[total-s for s in direct_sums]
        print('gain',unit//ceiling,*[sum(sign(v)==k for v in results) for k in (1,-1,0)])
    other = [i for i in range(164) if mins[i][0]<=0<=maxes[i][0]]
    print('uniform',sum(v>0 for v,_ in mins),sum(v<0 for v,_ in maxes),len(other))
    for i in other:
        rem = [row for j,g in enumerate(groups) if i!=j for row in g]
        roots,flat = scan(segments(rem,low,high),unit)
        print('mixed',i,'roots',len(roots),'flat',len(flat))
        for a,b,label in roots:
            print(label,F(unit,b),F(unit,a))
        for a,b in flat:
            print('flat',F(unit,b),F(unit,a))
    for label,op,scores in [('min',min,mins),('max',max,maxes)]:
        v = op(z for z,t in scores)
        i = next(j for j,(z,t) in enumerate(scores) if z==v)
        t = scores[i][1]
        assert direct([row for j,g in enumerate(groups) if i!=j for row in g],t)==v
        print(label,i,'%.11f'%F(unit,t),'%.12e'%F(v,163*256*unit**2))


if __name__=='__main__':
    assert bounds(1,5,(1,-6,8))==((-1,3),(3,5))
    study(*groups())
