"""Whole-night replay choice before or after surface assignment."""
from coupled_audit_switch_fixture import stored
from coupled_audit import np,ROOT,HERE,fields,indices,load_model,sha256
from coupled_audit_surface import scale
from fractions import Fraction

PLAN='459872ffea64ed0172f9b8e379279de528f1a57c0a031294a761a364341092ed'

def scores(data,start):
    rows=indices(data)[np.arange(start,start+128)]
    model=load_model()
    def difference(p,q):
        return abs(p-q).mean((0,2))
    def evaluate(fn):
        a,b=fn('stream'),fn('coarse')
        return [difference(a,t)-difference(b,t) for t in (fn('finer'),fn('fine'))]
    def scalar(key):
        v=data[key][rows]
        return (v[:,:,2]-v[:,:,1]).T[:,:,None]
    result={'scalar':np.array(evaluate(scalar)).T[:,:,None]}
    for mode in ('reference','neural'):
        out=[]
        for phase in range(4):
            def action(key):
                shader='reference' if key in ('fine','finer') else mode
                r=fields(data,np.full(128,phase),rows,key,shader,model)[...,3]
                return r[:,1]-r[:,0]
            out.append(evaluate(action))
        result[mode]=np.array(out).transpose(2,1,0)
    return result

def envelope(pairs):
    base=sum(a for a,b in pairs)
    gains=sorted((b-a,i) for i,(a,b) in enumerate(pairs) if b<a)
    chosen=[]
    previous=None
    for change,i in gains:
        if base<0:
            break
        previous=base
        base+=change
        chosen.append(i)
    return previous if base<0 else None,base,sorted(chosen)

def report(split,mode,array):
    n,_,m=array.shape
    flat,unit=scale(array.reshape(n,-1))
    costs=[(r[:m],r[m:]) for r in flat]
    def fmt(v):
        return '-' if v is None else f'{float(Fraction(v,n*unit)):.12f}'
    home=[[a[i%m],b[i%m]] for i,(a,b) in enumerate(costs)]
    base=sum(r[0] for r in home)
    assert base!=0
    sign=1 if base>0 else -1
    for j,step in enumerate(('2s','10s')):
        values=[sum(r[j] for r in home)]
        values.extend(sum(f(r[j]) for r in costs) for f in (min,max))
        print(split,mode,step,*map(fmt,values))
    print(split,mode,'mixed',*(fmt(sum(f(a+b) for a,b in costs)) for f in (min,max)))
    for rule,reduce in [('fixed',None),('some',min),('every',max)]:
        pairs=[[v*sign for v in r] for r in home] if reduce is None else [
            [reduce(sign*x for x in row) for row in r] for r in costs]
        prev,margin,chosen=envelope(pairs)
        print(split,mode,rule,len(chosen) if margin<0 else 'none',fmt(prev),fmt(margin),
              ','.join(map(str,chosen)) or '-')

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditSwitchPlan.md').read_bytes()).hexdigest()==PLAN
    for split,start in [('test',512),('longer',640)]:
        for mode,array in stored(start).items():
            report(split,mode,array)

if __name__=='__main__':
    main()
