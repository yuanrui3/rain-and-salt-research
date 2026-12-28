"""Fixed nights, balanced surface assignment. No weather resampling."""
from fractions import Fraction as F
from itertools import combinations
from math import sqrt
from coupled_audit_surface import HERE,ROOT,sha256,cross,scale,np

PLAN='685d7312abfc9dad6fd9b01ff950dba4c793a8221d418053447be27e24b5fc7d'

def moments(one,two):
    n=len(one)
    def center(rows):
        cols=list(map(sum,zip(*rows)))
        total=sum(cols)
        return [4*n*x-n*sum(r)-4*cols[j]+total for r in rows for j,x in enumerate(r)]
    a,b=map(center,(one,two))
    return F(sum(x*y for x,y in zip(a,b,strict=True)),(4*n)**2*4*n*(n-1))

def designs():
    home=np.arange(128)%4
    for i,j in combinations(range(128),2):
        if home[i]!=home[j]:
            p=home.copy()
            p[i],p[j]=p[j],p[i]
            yield 'swap',f'{i},{j}',p
    rng=np.random.Generator(np.random.PCG64(27411))
    for i in range(32768):
        yield 'draw',str(i),rng.permutation(home)

def pooled(data,p):
    return tuple(sum(row[j] for row,j in zip(rows,p,strict=True)) for rows in data)

def scores():
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
        a,b=cross(dict(raw),np.arange(640,768))[0,:2]
    return list(zip(scale(a),scale(b)))

def summarize(rows,units):
    n=len(rows[0])
    mean=[F(sum(map(sum,r)),4*n*u) for r,u in zip(rows,units,strict=True)]
    var=[moments(r,r)/(u*u) for r,u in zip(rows,units,strict=True)]
    cov=moments(*rows)/(units[0]*units[1])
    return [*map(float,mean),*map(sqrt,var),float(cov)/sqrt(var[0]*var[1])]

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditBalancePlan.md').read_bytes()).hexdigest()==PLAN
    rows,units=scores()
    home=pooled(rows,[i%4 for i in range(128)])
    assert home[0]>0>home[1]
    counts={k:[0]*5 for k in ('swap','draw')}
    first={}
    sample=[]
    for key,index,p in designs():
        a,b=pooled(rows,p.tolist())
        if key=='draw':
            sample.append((a/(128*units[0]),b/(128*units[1])))
        flags=(True,a<0,b>0,a<0<b,a==0 or b==0)
        for j,flag in enumerate(flags):
            if flag:
                counts[key][j]+=1
                if j and (key,j) not in first:
                    first[key,j]=(index,a/(128*units[0]),b/(128*units[1]),''.join(map(str,p.tolist())))
    print('design total rough normal both tie')
    for key in counts:
        print(key,*counts[key])
    print('law mean_rough mean_normal sd_rough sd_normal correlation')
    print('balanced',*(f'{x:.12f}' for x in summarize(rows,units)))
    a=np.array(sample)
    empirical=[*a.mean(0),*a.std(0),np.corrcoef(a.T)[0,1]]
    print('draws',*(f'{x:.12f}' for x in empirical))
    print('design event index rough normal assignment')
    for (key,j),(index,x,y,assignment) in sorted(first.items()):
        print(key,['','rough','normal','both','tie'][j],index,f'{x:.12f}',f'{y:.12f}',assignment)

if __name__=='__main__':
    main()
