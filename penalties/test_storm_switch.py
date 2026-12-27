"""Independent exact-budget dynamic program on separately grouped scalar scores."""
from pathlib import Path
from itertools import combinations
import numpy as np
from storm_switch import solve,PANEL
from storm_sites import collect,EPS


def validate(details):
    (x,u),(y,v)=[details[arm,'continuous','normal'] for arm in ('main','both')]
    answers=list(solve(x,y))
    n=len(x)
    lines=[]
    options=list(combinations(PANEL,5))
    costs=(v[:,options].mean(axis=2)-u[:,options].mean(axis=2))/n
    for j,seq,prev,post in answers:
        baseline=next(k for k,opt in enumerate(options) if j not in opt)
        dp=np.full(n+1,np.inf)
        dp[0]=0
        for row in costs:
            changed=np.minimum.reduce([row[k] for k in range(len(row)) if k!=baseline])
            new=dp+row[baseline]
            new[1:]=np.minimum(new[1:],dp[:-1]+changed)
            dp=new
        assert seq is not None and len(set(i for i,_ in seq))==len(seq)
        assert all(j!=z and z in PANEL for i,z in seq)
        assert np.flatnonzero(dp<0)[0]==len(seq)
        for change,(energy,rms) in [(seq[:-1],prev),(seq,post)]:
            use=dict(change)
            panel=[[z for z in PANEL if z!=use.get(i,j)] for i in range(n)]
            a,b=[np.take_along_axis(m,np.array(panel),axis=1).mean() for m in (u,v)]
            assert abs((b-a)-float(energy))<1e-20
            assert abs(dp[len(change)]-float(energy))<1e-20
            assert abs(np.sqrt(b)-np.sqrt(a)-rms)<1e-15
        assert post[1]<-EPS
        lines.append(f'| {j} | {len(seq)} | {float(prev[0]):.6e} | {prev[1]*1e6:.5f} | {float(post[0]):.6e} | {post[1]*1e6:.5f} |')
        print(j,len(seq),float(prev[0]),prev[1],float(post[0]),post[1],post[1]<-EPS)
    smallest=min(answers,key=lambda r:(len(r[1]),r[0]))
    assert smallest[:2]==(0,[(30,11),(151,11),(58,11)])
    text=Path(__file__).with_name('StormSwitch.md').read_text()
    assert lines==[r for r in text.splitlines() if r.startswith('| ') and r[2].isdigit()]
    assert '30, 151 and 58' in text
    print('Shortest',smallest[:2])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    details={}
    collect(Path(__file__).resolve().parents[1],details)
    validate(details)
