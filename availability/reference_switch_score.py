"""Score fixed predictions against two alternative numerical references."""
import json
from pathlib import Path
import numpy as np
from full_cross_score import t,trial,verify_design,contrast,ROOT
from reference_switch import limits,preference
from test_reference_switch import check


def match(states):
    # Export positions 1 and 2 are parked and idle at 180 s per DATA.md.
    with (ROOT/'finer.jsonl').open() as a,(ROOT/'pairs.jsonl').open() as b:
        for i in range(512):
            for j in range(2):
                u,v = json.loads(next(a)),json.loads(next(b))
                assert u[:4]==v[:4] and u[:2]==[i,'train']
                assert u[4][1]==v[4][1]
                for step,row in [(2,u),(10,v)]:
                    assert len(row[4][0])==3
                    np.testing.assert_array_equal(row[4][0][1:],states[step][i,j])


def collect():
    check()
    states=t.base.inputs()
    match(states)
    grids=verify_design()
    table=trial.fit(*trial.training())
    predictions={s:dict(t.forecast(s,states[s]),Replay=states[s]) for s in (2,10)}
    out={(s,g,a):np.full((4,4,512,3),np.nan) for s in (2,10) for g in t.GROUPS for a in t.ARMS}
    for p in range(4):
        for j,uv in enumerate(grids):
            target={s:contrast(states[s],uv,p,'reference',table,None) for s in (2,10)}
            gap=abs(target[2]-target[10])
            for s in (2,10):
                for arm in t.ARMS:
                    z=predictions[s][arm]
                    n=contrast(z,uv,p,'neural',table,None)
                    l=contrast(z,uv,p,'table',table,None)
                    a,b=[abs(n-target[k])-abs(l-target[k]) for k in (s,12-s)]
                    assert np.all(abs(a-b)<=2*gap+1e-12)
                    for group,subset in t.GROUPS.items():
                        out[s,group,arm][p,j]=np.stack(
                            [v[...,subset].mean((1,2)) for v in (a,b,gap)],axis=1)
    return out


def run(path):
    prior={(int(r[0]),r[1],r[2]):[float(r[i]) for i in (3,4,7)]
           for r in map(str.split,path.read_text().splitlines()[1:])}
    assert len(prior)==12
    rows=[]
    i=np.arange(512)
    k=i%4
    for key,x in collect().items():
        assert np.isfinite(x).all()
        diagonal=np.stack([x[j,j] for j in range(4)]).mean(0)
        groups=x[k,k,i],diagonal,x.mean((0,1))
        for label,values,expected in zip('ADF',groups,prior.pop(key),strict=True):
            a,b,g=values.T
            assert abs(a.mean()-expected)<=1.1e-10
            low,high,lost,reverse=limits(a.tolist(),b.tolist())
            metrics=[a.mean(),b.mean(),g.mean(),float(low),float(high)]
            rows.append((*key,label,*(f'{v:.12f}' for v in metrics),
                         preference(a.mean()),preference(b.mean()),lost,reverse))
    assert not prior and len(rows)==36
    print('source_step lights source weights matched alternate target_distance low high matched_sign alternate_sign lose reverse')
    for row in rows:
        print(*row)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(__file__).with_name('full_cross.txt'))
