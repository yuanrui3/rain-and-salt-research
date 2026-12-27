"""Cross-check deletion by decoding the observed words after each projection."""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from joint_sites import search,CASES,EPS
from storm_sites import PANEL


def independent_panels(root,phases,k):
    sys.path.insert(0,str(root/'contact'))
    from test_transfer_panel import independent
    # Encode each three-reading signed word at its own bit positions.
    # A projection is lossless precisely when 33 labels survive masking.
    tests=[]
    for phase in phases:
        delta=np.diff(np.floor(independent(root,phase)*255+.5).astype(int),axis=1)
        assert np.max(abs(delta))<=255
        for start in (109,110,111):
            tests.append([sum((int(delta[j,i+t])+255)<<(27*j+9*t)
                              for j in range(16) for t in range(3))
                          for i in range(start,start+33)])
    valid=set()
    for choice in combinations(range(16),k-1):
        mask=sum(((1<<27)-1)<<(27*j) for j in choice)
        if all(len({v&mask for v in words})==33 for words in tests):
            valid.add(choice)
    return {s for s in combinations(range(16),k) if all(t in valid for t in combinations(s,k-1))}


def verify_weather(details,panel):
    idx=np.array(list(combinations(panel,len(panel)-1)))
    for tag,c in CASES:
        a,b=[details[m,tag,c][1][:,idx].mean(axis=2) for m in ('main','both')]
        low=(b-a).min(axis=1).mean()
        maximum=sum(np.sqrt(t.max(axis=1).mean()) for t in (a,b))
        yield low,max(low,0)/maximum


def validate(root,details):
    expected=[(6,9,9,7,9,0,0,0),(7,401,401,369,401,102,102,2),(8,34,34,34,34,16,16,0)]
    rows=[]
    lines=Path(__file__).with_name('JointSites.md').read_text().splitlines()
    assert not independent_panels(root,(100,),5)
    assert not independent_panels(root,(100,101,102,103),7)
    for phases in ((100,),(100,101,102,103)):
        for k,passed,winners in search(root,details,phases):
            assert set(passed)==independent_panels(root,phases,k)
            for choice,b in passed.items():
                other=np.array(list(verify_weather(details,choice)))
                np.testing.assert_allclose(b,other,atol=1e-17,rtol=1e-10)
                assert np.array_equal(b[:,0]>0,other[:,0]>0)
                assert np.array_equal(b[:,1]>EPS,other[:,1]>EPS)
            if k==6:
                assert passed[PANEL][3,0]<0
            scores=np.array(list(passed.values()))
            ok=scores[:,:,1]>EPS
            weak=(scores[:,:,0]>0)&~ok
            assert not weak[:,:3].any()
            assert [s for s,t in zip(passed,ok) if t.all()]==winners
            rows.append((k,len(passed),*ok.sum(axis=0),len(winners),weak.sum()))
            tag='100' if len(phases)==1 else '100–103'
            assert '| '+tag+' | '+' | '.join(map(str,rows[-1][:-1]))+' |' in lines
            print('PASS',k,len(passed),len(winners))
            if winners:
                label=' '.join(map(str,winners[0]))
                assert '| '+label+' | '+' | '.join(f'{v:.6e}' for v in passed[winners[0]][:,1])+' |' in lines
                print('first',winners[0],*[f'{v:.6e}' for v in passed[winners[0]][:,1]])
            for s,b in passed.items():
                if b[3,0]>0 and b[3,1]<=EPS:
                    print('weak',s,*b[3])
    assert rows==expected


def extensions(root,details):
    from joint_sites import extend,witness
    result=[]
    for phases in ((100,),(100,101,102,103)):
        for k,options in extend(root,details,phases):
            direct=independent_panels(root,phases,k)
            valid=[s for s in direct if set(PANEL)<=set(s) and
                   all(b>EPS for e,b in verify_weather(details,s))]
            assert sorted(tuple(j for j in s if j not in PANEL) for s in valid)==options
            result.append((k,len(options),options[:1]))
            print('extension',len(phases),k,len(options),options[:1])
    values=[]
    for k,passed,_ in search(root,details,(100,)):
        for panel,b in passed.items():
            if k==6 or (0<b[3,1]<=EPS):
                idx=np.array(list(combinations(panel,k-1)))
                x,y=[details[m,'continuous','normal'][1][:,idx].mean(axis=2) for m in ('main','both')]
                chosen=(y-x).argmin(axis=1)
                a,c=[np.sqrt(t[np.arange(164),chosen].mean()) for t in (x,y)]
                rms=witness(details,panel)
                assert abs(rms-(c-a))<1e-15
                print('witness',panel,rms)
                values.append(rms)
    assert result==[(7,0,[]),(8,9,[(2,12)]),(8,0,[]),(9,17,[(2,8,12)])]
    assert len(values)==11 and all(x< -EPS for x in values[:9])
    assert all(0<x<=EPS for x in values[9:])
    assert [f'{x*1e10:.5f}' for x in values[9:]]==['2.20844','1.29680']
