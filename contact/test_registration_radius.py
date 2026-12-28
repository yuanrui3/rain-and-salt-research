from registration_radius import HERE,PLAN,sha256,c,np,matrices,gap,limited,EPS
assert __debug__ and sha256((HERE/'RegistrationRadiusPlan.md').read_bytes()).hexdigest()==PLAN
def d(i,j):
    x,y=divmod(int(i),13)
    a,b=divmod(int(j),13)
    return (x-a)**2+(y-b)**2

def check(g,a,p,x,y,radius):
    assert sorted(p)==list(range(len(g)))
    for i,s in enumerate(g):
        assert d(s,g[p[i]])<=radius and a[i,p[i]]==x[i]+y[p[i]]
        for j,t in enumerate(g):
            if d(s,t)<=radius:
                assert a[i,j]>=x[i]+y[j]
rows=iter((HERE/'registration-radius.txt').read_text().splitlines()[1:])
table=c.trial.fit(*c.trial.training())
for t in (3,7,8):
    states,target=c.ref.oracle(t)
    groups,values=matrices(states,target,table)
    costs=gap(values['table'],values['neural'],1)
    last=None
    for radius in (0,1):
        time,r,z,count,total,peak,first,second,order=next(rows).split()
        assert (int(time),int(r))==(t,radius)
        ids=list(map(int,order.split(',')))
        assert sorted(ids)==list(range(221)) and np.array_equal(states[:,ids],states)
        ds=[d(i,j) for i,j in enumerate(ids)]
        assert (sum(v>0 for v in ds),sum(ds),max(ds))==(int(count),int(total),int(peak))
        assert max(ds)==radius
        value,perm=limited(groups,costs,radius,check)
        assert f'{float(value):.14e}'==z and (value>EPS)==bool(radius)
        assert last is None or value>=last
        last=value
        def score(name):
            a=c.render(states,name,table)
            delta=a[1,ids]-a[0]-(target[1,ids]-target[0])
            return np.linalg.norm(delta[:,:3],axis=1).mean()
        u,v=score('table'),score('neural')
        c.close([u,v,u-v],list(map(float,[first,second,z])))
assert not list(rows)
