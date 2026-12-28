"""Verify the phase-100 bridge, all dual bounds, site masks and signed responses."""
from math import floor
from linkage_phase import HERE,PLAN,sha256,c,np,prepare_phase,TIMES,PHASES,worst,evaluate,fmt
from test_registration_radius import d
from registration_trace import prepare

assert __debug__ and sha256((HERE/'LinkagePhasePlan.md').read_bytes()).hexdigest()==PLAN
def direct(values,ids):
    _,target,neural,lookup=values
    def score(a):
        delta=a[1,ids]-a[0]-(target[1,ids]-target[0])
        return np.sqrt(np.sum(delta[:,:3]**2,axis=1)).mean()
    return score(lookup)-score(neural)

def mask(data):
    states=np.concatenate([v[0] for v in data.values()])
    output=data[2][2]
    tags=[[tuple(floor((float(x)+1)*127.5+.5) for x in a[:2]) for a in branch] for branch in output]
    base=np.zeros((221,221),bool)
    checked=base.copy()
    for i in range(221):
        for j in range(221):
            if d(i,j)<=1 and np.array_equal(states[:,i],states[:,j]):
                base[i,j]=True
                checked[i,j]=tags[0][i]==tags[1][j]
    return base,checked

def dual(bins,terms,allowed,registered):
    def verify(g,m,p,x,y,r):
        a,u=terms[bins.index(g)]
        sign=-1 if registered>0 else 1
        assert sorted(p)==list(range(len(g)))
        for i,s in enumerate(g):
            assert allowed[s,g[p[i]]]
            for j,t in enumerate(g):
                if allowed[s,t]:
                    assert x[i]+y[j]<=sign*a[i,j]
                    if p[i]==j:
                        assert x[i]+y[j]==sign*a[i,j]
    return verify

def verdict(a,b):
    if abs(a)<=1e-12:
        return 'tie'
    return 'reverse' if min(a,b)<-1e-12 and max(a,b)>1e-12 else 'no'

def main():
    table=c.trial.fit(*c.trial.training())
    original,prior=prepare(table)
    rows=iter((HERE/'linkage-phase.txt').read_text().splitlines()[1:])
    swap=(HERE/'linkage-swap.txt').read_text().splitlines()[1].split()
    ids=list(map(int,swap[-1].split(',')))
    code=(HERE/'linkage-code.txt').read_text().splitlines()
    for phase in PHASES:
        data,bins,base,checked,costs=prepare_phase(phase,table)
        assert bins==original
        np.testing.assert_array_equal([base,checked],mask(data))
        assert base[np.arange(221),ids].all()
        wins=[]
        for t in c.TIMES:
            now=data[t]
            states=c.ref.oracle(t)[0]
            assert np.array_equal(now[0],states)
            if phase==100:
                assert np.array_equal(now[1],c.ref.oracle(t)[1])
                for order in (np.arange(221),ids):
                    assert evaluate(bins,costs[t],order)==evaluate(original,prior[t],order)
            a,b=direct(now,np.arange(221)),direct(now,ids)
            row=next(rows).split()
            assert row[:2]==[str(phase),str(t)]
            c.close([a,b],list(map(float,row[2:4])))
            assert row[4]==verdict(a,b)
            if t in TIMES:
                wins.append(row[4]=='reverse')
                if phase==100:
                    assert row[3]==swap[5+TIMES.index(t)]
                for j,allowed in enumerate((base,checked)):
                    reg=evaluate(bins,costs[t],np.arange(221))
                    value,perm=worst(bins,costs[t],allowed,reg,dual(bins,costs[t],allowed,reg))
                    assert allowed[np.arange(221),perm].all()
                    actual=direct(now,perm)
                    c.close(actual,float(value))
                    assert row[5+2*j:7+2*j]==[fmt(value),verdict(a,actual)]
                    if phase==100:
                        assert fmt(value)==code[1+2*j].split()[6+TIMES.index(t)]
            if t in (12,13):
                c.close(a,b)
            if t>=14:
                assert a==b==0
        assert next(rows).split()==['summary',str(phase),str(int(all(wins))),
                str(sum(not checked[i,j] for i,j in enumerate(ids))),str(base.sum()-221),str(checked.sum()-221)]
    assert not list(rows)

if __name__=='__main__':
    main()
