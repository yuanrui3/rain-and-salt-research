"""Gain regions for an arbitrary common probability of crossed schedules."""
from collections import Counter
from clip_crossing import segments,direct,scan,value,sign,F,read,light,np,encode


def cells():
    pred,ref = read()
    def view(x):
        return light(x,'float')[...,9:17].transpose(0,3,4,1,2).reshape(20992,-1)
    t = view(ref)
    arms = [view(pred[k]) for k in ('both','main')]
    assert t.shape==(20992,2)
    same,cross,allfour = Counter(),Counter(),Counter()
    for w,y in zip((1,-1),arms):
        for a,b,c,d,u,v in np.column_stack([y,t]).tolist():
            for x,z in ((a,b),(c,d)):
                same[x,z,u,v] += w
            for x,z in ((a,d),(c,b)):
                cross[x,z,u,v] += w
            for x in (a,c):
                for z in (b,d):
                    allfour[x,z,u,v] += w
    data = [encode((w,k) for k,w in f.items()) for f in (same,allfour,cross)]
    unit = data[0][0]
    assert all(u==unit for u,_ in data)
    return unit,[rows for _,rows in data],arms,t


def floating(arms,target,g):
    t = np.minimum(target,1/g)
    truth = t[:,0]-t[:,1]
    scores = []
    for y in arms:
        a,b,c,d = np.minimum(y,1/g).T
        err = np.array([a-b,c-d,a-d,c-b])-truth
        scores.append([np.sqrt(np.mean(part**2)) for part in (err[:2],err,err[2:])])
    return np.subtract(*scores)


def run():
    unit,data,arms,target = cells()
    parts = [list(segments(rows,unit//64,unit*16)) for rows in data]
    for a,b,c in zip(*parts,strict=True):
        assert a[:2]==b[:2]==c[:2]
        assert tuple(x+y for x,y in zip(a[2],c[2]))==b[2]
    print('internal',len(parts[0])-1)
    cuts,groups = [],[]
    for j,(rows,group) in enumerate(zip(data,parts)):
        roots,flat = scan(group,unit)
        print('panel',j,'roots',len(roots),'flat',len(flat))
        assert not flat
        groups.append([(unit/y,unit/x,kind) for x,y,kind in reversed(roots)])
        assert direct(rows,unit//64) and direct(rows,unit*16)
        for x,y,kind in reversed(roots):
            l,r = unit/y,unit/x
            scale = 10**10
            start,stop = int(l*scale),-int(-r*scale//1)
            assert F(start,scale)<=l<=r<=F(stop,scale) and stop-start<=10
            print(j,kind,'%.10f %.10f'%(start/scale,stop/scale))
            assert r-l<=F(1,10**9)
            if j==0:
                assert len(roots)==1 and F('24.323918047')<l<=r<F('24.323918048')
            if j!=1:
                cuts.append((l,r,j))
    bounds = [F(1,16)]
    for l,r,j in sorted(cuts):
        assert bounds[-1]<l<=r
        bounds.extend([l,r])
    bounds.append(F(64))
    for l,r in zip(bounds[::2],bounds[1::2]):
        g = (l+r)/2
        diff = floating(arms,target,float(g))
        orders = [sign(direct(rows,unit/g)) for rows in data]
        assert np.array_equal(np.sign(diff),orders)
        print('region','%.10f %.10f'%(l,r),orders[0],orders[2])
    for g in (F(1,16),F(1,4),F(1),F(4),F(16),F(64)):
        diff = floating(arms,target,float(g))
        orders = [sign(direct(rows,unit/g)) for rows in data]
        assert np.array_equal(np.sign(diff),orders)
        print('gain',g,'exact',*orders,'band',*[int(x>1e-10)-int(x< -1e-10) for x in diff])
    return groups


if __name__=='__main__':
    run()
