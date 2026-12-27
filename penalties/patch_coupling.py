"""Integer assignment and certificates for two uniform observation clocks."""
from patch_clocks import np,dictionary,N,fixture,load_model,matrices


def minimize(cost):
    n = len(cost)
    assert cost.shape==(n,n)
    row = [0]*(n+1)
    col = [0]*(n+1)
    match = [0]*(n+1)
    for root in range(1,n+1):
        match[0] = root
        slack = [float('inf')]*(n+1)
        parent = [0]*(n+1)
        seen = set()
        j = 0
        while match[j]:
            seen.add(j)
            i = match[j]
            for k in range(1,n+1):
                if k not in seen:
                    gap = int(cost[i-1,k-1])-row[i]-col[k]
                    if gap<slack[k]:
                        slack[k] = gap
                        parent[k] = j
            delta,j = min((slack[k],k) for k in range(1,n+1) if k not in seen)
            for k in range(n+1):
                if k in seen:
                    row[match[k]] += delta
                    col[k] -= delta
                else:
                    slack[k] -= delta
        while j:
            match[j] = match[parent[j]]
            j = parent[j]
    perm = np.argsort(match[1:])
    return perm,np.array(row[1:]),np.array(col[1:])


if __name__=='__main__':
    starts,reps = dictionary()
    decoded = np.repeat(reps,np.diff(starts+[N]))
    for name,e in fixture(load_model())[2].items():
        for step in (0,10):
            a,b = matrices(e,step,decoded)
            d = b-a
            t = np.arange(60)
            cyclic = [d[t,(t+k)%60].sum() for k in t]
            for label,sign in [('min',1),('max',-1)]:
                p,u,v = minimize(sign*d)
                total = int(d[t,p].sum())
                target = (min if sign==1 else max)(cyclic)
                print(name,step,label,total,cyclic.index(target),target,abs(total-target),d.sum())
                print('columns',*p)
                print('row',*(sign*u))
                print('col',*(sign*v))
