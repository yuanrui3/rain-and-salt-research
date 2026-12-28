"""Balanced reassignment of complete weather pairs to four fixed surfaces."""
from fractions import Fraction as F
from itertools import permutations
from coupled_audit import HERE,ROOT,sha256,fields,indices,load_model,metrics,np

PLAN='6d43a80da47a9abd3f2e49baa1beaf4d9649a1260e5fe737c9adce81c5ad5e2f'
KEYS=('rough','normal','order','action')
ARMS=(('stream','neural'),('coarse','neural'),('finer','neural'),('finer','procedural'))
CYCLES=[tuple(zip(p,p[1:]+p[:1])) for n in (2,3,4) for p in permutations(range(4),n) if p[0]==min(p)]

def cross(data,ids):
    model=load_model()
    rows=indices(data)[ids]
    out=[]
    for j in range(4):
        phase=np.full(128,j)
        truth=fields(data,phase,rows,'finer','reference',model)
        losses=[metrics(fields(data,phase,rows,*arm,model),truth) for arm in ARMS]
        out.append([losses[0]-losses[1],losses[2]-losses[3]])
    return np.array(out).transpose(1,3,2,0)

def scale(cost):
    unit=max(float(v).as_integer_ratio()[1] for v in cost.flat)
    return [[int(float(v)*unit) for v in row] for row in cost],unit

def optimize(cost):
    assert len(cost)>0 and len(cost)%4==0
    assignment=[i%4 for i in range(len(cost))]
    while True:
        edges={}
        for i,(a,row) in enumerate(zip(assignment,cost,strict=True)):
            for b in range(4):
                pair=row[b]-row[a],i
                if (a,b) not in edges or pair<edges[a,b]:
                    edges[a,b]=pair
        change,cycle=min((sum(edges[e][0] for e in chain),chain) for chain in CYCLES)
        if change>=0:
            break
        for a,b in cycle:
            assignment[edges[a,b][1]]=b
    price=[0]*4
    for _ in range(3):
        price=[min(price[a]+edges[a,b][0] for a in range(4)) for b in range(4)]
    return assignment,price

def evidence(cost):
    baseline=sum(row[i%4] for i,row in enumerate(cost))
    crossed=F(sum(map(sum,cost)),4)
    low=sum(map(min,cost))
    high=sum(map(max,cost))
    bounds=[]
    for sign in (1,-1):
        assignment,price=optimize([[sign*v for v in row] for row in cost])
        assert all(assignment.count(i)==len(cost)//4 for i in range(4))
        bounds.append(sum(row[j] for row,j in zip(cost,assignment,strict=True)))
    a,b=bounds
    assert low<=a<=min(crossed,baseline)<=max(crossed,baseline)<=b<=high
    return (baseline,crossed,a,b,low,high)

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditSurfacePlan.md').read_bytes()).hexdigest()==PLAN
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as f:
        data=dict(f)
    print('split comparison endpoint original crossed balanced_min balanced_max free_min free_max reversed zero_bound')
    for split,start in [('test',512),('longer',640)]:
        costs=cross(data,np.arange(start,start+128))
        for name,tensor in zip(('state','material'),costs,strict=True):
            for key,m in zip(KEYS,tensor,strict=True):
                c,unit=scale(m)
                vals=evidence(c)
                ref,_,a,b,*rest=vals
                assert ref!=0
                print(split,name,key,*(f'{float(F(z,128*unit)):.12f}' for z in vals),
                      int(min(ref*a,ref*b)<0),int(a==0 or b==0))

if __name__=='__main__':
    main()
