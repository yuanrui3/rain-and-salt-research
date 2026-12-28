"""Verify the two terminal certificates without a weight search."""
from fractions import Fraction as Q
from linkage_phase_joint import HERE,PLAN,sha256,PAIRS,c,np,prepare_phase,combine,solve,EPS,PHASES
from test_linkage_phase import direct,mask

assert __debug__ and sha256((HERE/'LinkagePhaseJointPlan.md').read_bytes()).hexdigest()==PLAN
table=c.trial.fit(*c.trial.training())
data={p:prepare_phase(p,table) for p in PHASES}
bins=data[100][1]
allowed=mask(data[100][0])[0]
rows=(HERE/'linkage-phase-joint.txt').read_text().splitlines()[1:]

def verify(row,index):
    fields=row.split()
    names=[('101','win','1','0,1'),('100+101','excluded','6','0,1,0,1')]
    assert tuple(fields[:4])==names[index]
    ids=list(map(int,fields[-1].split(',')))
    assert sorted(ids)==list(range(221)) and allowed[np.arange(221),ids].all()
    scores=[direct(data[p][0][t],ids) for p,t in PAIRS]
    c.close(scores,list(map(float,fields[5:-1])))
    for p in PHASES:
        assert direct(data[p][0][7],ids)==direct(data[p][0][8],ids)
    weights=list(map(int,fields[3].split(',')))
    terms=[data[p][-1][t] for p,t in (PAIRS[:4] if index else PAIRS[2:4])]
    matrix=list(combine(terms,weights))
    phases=[100,101] if index else [101]
    def check(g,a,order,u,v,radius):
        h=bins.index(g)
        scale=matrix[h][1]
        assert sorted(order)==list(range(len(g)))
        for i,source in enumerate(g):
            assert allowed[source,g[order[i]]]
            for j,target in enumerate(g):
                if not allowed[source,target]:
                    continue
                val=Q()
                for p in phases:
                    values,unit=data[p][-1][7][h]
                    val+=Q(values[i,j],unit)
                val/=len(phases)
                potential=Q(u[i]+v[j],scale)
                assert potential<=val
                if order[i]==j:
                    assert potential==val
    best,_=solve(bins,matrix,allowed,check)
    assert f'{float(best):.14e}'==fields[4]
    if index:
        assert best<0
        c.close(float(best),(scores[1]+scores[3])/2)
    else:
        assert best>EPS and min(scores[2:4])>1e-12
        c.close(float(best),scores[3])

assert len(rows)==2
for i,row in enumerate(rows):
    verify(row,i)
