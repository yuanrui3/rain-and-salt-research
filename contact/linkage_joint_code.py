"""One passing assignment for every comparison, or a weighted exclusion."""
from linkage_tolerance import HERE,sha256,c,np,prepare,differences,TIMES,RADII,EPS,optimize,evaluate,fmt
from registration_mix import mix

PLAN='fd477192d25d40a60f7664afa6ea59d8026cf0ce0f1e9e62b1141dce42a7adf3'

def analyze(r,bins,costs,delta):
    saved=[row.split() for row in (HERE/'linkage-tolerance.txt').read_text().splitlines()[1:]
           if row.split()[0]==str(r)]
    lower=max(int(row[4]) for row in saved)
    for q in range(lower,256):
        for row in saved:
            if int(row[4])==q and int(row[-2])==3:
                ids=list(map(int,row[-1].split(',')))
                a,b,v=[evaluate(bins,costs[t],ids) for t in TIMES]
                assert a>EPS and b==v>EPS and (delta[np.arange(221),ids]<=q).all()
                print(r,lower,q,'saved'+row[1],'-',fmt(a),fmt(b),'win',row[-1])
                return
        for k in range(101):
            peak,ids=optimize(bins,list(mix(costs,k)),delta<=q,r)
            a,b,v=[evaluate(bins,costs[t],ids) for t in TIMES]
            assert b==v and peak*100==k*a+(100-k)*b
            status='win' if min(a,b)>EPS else 'exclude' if peak<=EPS else 'continue'
            order=','.join(map(str,ids)) if status!='continue' else '-'
            print(r,lower,q,k,fmt(peak),fmt(a),fmt(b),status,order)
            if status=='win':
                return
            if status=='exclude':
                break
        else:
            print(r,'open',q)
            return
    print(r,'impossible')

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'LinkageJointCodePlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bins,costs=prepare(table)
    print('r2 lower q source peak gap3 gap7 status order')
    for r in RADII:
        analyze(r,bins,costs,differences(table,bins,r))
