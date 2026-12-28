"""One balanced surface assignment and one reference per whole night."""
from coupled_audit_switch_fixture import stored
from fractions import Fraction as F
from coupled_audit_switch import scores,scale,sha256,HERE,ROOT,np
from coupled_audit_surface import optimize

PLAN='702041def18e0d9b3820a331c52fef219dd0c667cfe06bdb088b5aea4ac7f88a'

def solve(rows,p):
    # Minimize negatives multiplied through by the penalty denominator.
    num,den=p.numerator,p.denominator
    cost=[[-max(x*den,y*den-num) for x,y in zip(a,b,strict=True)] for a,b in rows]
    choice,price=optimize(cost)
    base=sum(a[j] for (a,b),j in zip(rows,choice,strict=True))
    gains=sorted(((b[j]-a[j],i) for i,((a,b),j) in enumerate(zip(rows,choice,strict=True))
                  if b[j]>a[j]),reverse=True)
    count=sum(v*den>num for v,i in gains)
    total=base+sum(v for v,i in gains[:count])
    return dict(p=p,choice=choice,price=price,count=count,total=total,base=base,gains=gains)

def search(rows):
    n=len(rows)
    right=solve(rows,F(0))
    left=solve(rows,F(max(0,max(y-x for a,b in rows for x,y in zip(a,b,strict=True)))+1))
    bank=[left,right]
    while left['total']<=0<right['total'] and len(bank)<256:
        p=F(right['total']-left['total'],right['count']-left['count'])
        if p in (r['p'] for r in bank):
            break
        mid=solve(rows,p)
        bank.append(mid)
        if mid['total']-p*mid['count']==left['total']-p*left['count']:
            break
        if mid['total']>0:
            right=mid
        else:
            left=mid
    last=first=None
    for k in range(n+1):
        ub,ix=min((s['total']+s['p']*(k-s['count']),i) for i,s in enumerate(bank))
        lo,jx=max((s['base']+sum(v for v,i in s['gains'][:k]),i) for i,s in enumerate(bank))
        assert lo<=ub
        if ub<=0:
            last=k,ub,bank[ix]
        if lo>0 and first is None:
            first=k,lo,bank[jx]
    return last,first,len(bank)

def emit(mode,label,k,value,s,unit):
    mean=F(value,len(s['choice'])*unit)
    print(mode,label,k,f'{float(mean):.12f}',mean,'penalty',s['p']/unit,'unit',unit)
    print('assignment',''.join(map(str,s['choice'])))
    print('prices',*s['price'])
    print('adjusted',*sorted(i for v,i in s['gains'][:s['count']]))
    print('feasible',*sorted(i for v,i in s['gains'][:k]))

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditQuotaPlan.md').read_bytes()).hexdigest()==PLAN
    for mode,tensor in stored(512).items():
        if mode=='scalar':
            continue
        flat,unit=scale(tensor.reshape(128,8))
        rows=[(r[:4],r[4:]) for r in flat]
        for j,label in enumerate(('2s','10s')):
            fixed=[(r[j],r[j]) for r in rows]
            s=solve(fixed,F(0))
            emit(mode,label,0,s['total'],s,unit)
        last,first,count=search(rows)
        print(mode,'calls',count)
        for item,label in ((last,'upper'),(first,'witness')):
            if item is not None:
                emit(mode,label,*item,unit)
            else:
                print(mode,label,'absent')

if __name__=='__main__':
    main()
