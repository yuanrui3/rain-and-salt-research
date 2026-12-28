from schedule_alias_support import HERE,sha256,cases,np,folds
from fractions import Fraction as F

PLAN='e14e75a10f168a6bc8f146a172a7a48bebe57833da9d5d9abc4dd50621714bee'

def tables():
    rows=list(cases())[:4]
    unit=max(r[-1] for r in rows)
    x={name+'_'+label:v[:,:,j]*(unit//s) for name,_,_,v,s in rows
       for j,label in enumerate(['r','n'],2)}
    late={r.split()[0]:list(map(int,r.split()[3].split(',')))
          for r in (HERE/'schedule-cross-witness.txt').read_text().splitlines()[1:]}
    for row in (HERE/'schedule-cross.txt').read_text().splitlines()[1:-1]:
        group,a,b,t,_,status,_=row.split()
        if status=='excluded':
            p,q=F(t).as_integer_ratio()
            z=p*x[a]+(q-p)*x[b]
            yield group,'bound',z.min(axis=1)[:,None],q*unit
        else:
            bits=np.isin(np.arange(164),late[group]).astype(int)
            z=np.stack([v[np.arange(164),bits] for k,v in x.items() if k[:-2] in group.split(',')],axis=1)
            yield group,'witness',z,unit
    group='history,schedule,both'
    z=sum(x[name+'_n'] for name in group.split(','))
    yield group,'bound',z.min(axis=1)[:,None],3*unit

def main():
    assert __debug__ and sha256((HERE/'ScheduleStabilityPlan.md').read_bytes()).hexdigest()==PLAN
    f=folds()
    intact=set(range(164))
    joint=set(range(4))
    print('group kind full broken ids worst value folds f0 f1 f2 f3')
    for group,kind,x,unit in tables():
        total=x.sum(axis=0)
        def stat(v,n):
            return F(max(v),unit*(164-n))
        def ok(t):
            return (t*10**9>=-1)==(kind=='bound')
        full=stat(total,0)
        assert ok(full)
        singles=[stat(total-row,1) for row in x]
        parts=[stat(total-x[f==i].sum(axis=0),int(sum(f==i))) for i in range(4)]
        bad=[i for i,v in enumerate(singles) if not ok(v)]
        worst=singles.index((min if kind=='bound' else max)(singles))
        intact.difference_update(bad)
        joint.intersection_update(i for i,t in enumerate(parts) if ok(t))
        def fmt(v):
            return f'{float(v):.12e}'
        print(group,kind,fmt(full),len(bad),','.join(map(str,bad)) or '-',worst,
              fmt(singles[worst]),sum(map(ok,parts)),*map(fmt,parts))
    print('joint',len(intact),len(joint))

if __name__=='__main__':
    main()
