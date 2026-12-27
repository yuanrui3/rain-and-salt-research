"""Compare absolute losses at supplied-state and replay targets."""
from pathlib import Path
import numpy as np
from full_cross_score import t,trial,verify_design,contrast
from full_cross import sign
from cross_offset import terms
from test_cross_offset import check


def measure():
    check()
    grids = verify_design()
    table = trial.fit(*trial.training())
    states = t.base.inputs()
    for step in (2,10):
        y = states[step]
        forecast = dict(t.forecast(step,y),Replay=y)
        cells = {(step,g,a):np.full((4,4,512,6),np.nan) for g in t.GROUPS for a in t.ARMS}
        for p in range(4):
            for j,uv in enumerate(grids):
                ref = contrast(y,uv,p,'reference',table,None)
                for arm in t.ARMS:
                    z = forecast[arm]
                    x = contrast(z,uv,p,'reference',table,None)
                    n = contrast(z,uv,p,'neural',table,None)
                    l = contrast(z,uv,p,'table',table,None)
                    values = terms(ref,x,n,l)
                    if arm=='Replay':
                        assert all(not np.any(v) for v in values[-2:])
                    for group,subset in t.GROUPS.items():
                        cells[step,group,arm][p,j] = np.stack(
                            [v[...,subset].mean(axis=(1,2)) for v in values],axis=1)
        yield from cells.items()


def summarize(x):
    bn,bl,tn,tl,cn,cl = x.reshape(-1,6).mean(0)
    b,total = bn-bl,tn-tl
    assert abs(total-(b-cn+cl))<=1e-10
    sb,st = sign(b),sign(total)
    w = None
    if sb*st<0:
        w = b/(b-total)
        assert 0<w<1
        neural = (1-w)*x[...,0]+w*x[...,2]
        lookup = (1-w)*x[...,1]+w*x[...,3]
        assert abs(neural.mean()-lookup.mean())<=1e-10
    return b,cn,cl,total,sb,st,w


def run(path):
    rows = path.read_text().splitlines()[1:]
    earlier = {(int(r[0]),r[1],r[2]):[float(r[i]) for i in (3,4,7)]
               for r in map(str.split,rows)}
    assert len(earlier)==12
    output = []
    for key,cells in measure():
        assert np.isfinite(cells).all()
        i = np.arange(512)
        k = i%4
        groups = (cells[k,k,i],cells[np.arange(4),np.arange(4)],cells)
        stats = list(map(summarize,groups))
        np.testing.assert_allclose([v[3] for v in stats],earlier.pop(key),rtol=0,atol=1.1e-10)
        output.append((key,stats))
    assert not earlier
    print('row step group source weights B neural_offset table_offset T sign_B sign_T agree replay_fraction')
    print('change step group source delta_B delta_net_offset delta_T reversal_B reversal_T')
    for key,stats in output:
        for label,(b,cn,cl,v,sb,st,w) in zip('ADF',stats,strict=True):
            print('row',*key,label,*(f'{z:.12f}' for z in (b,cn,cl,v)),
                  sb,st,int(sb*st>0),'-' if w is None else f'{w:.9f}')
        a,_,f = stats
        diff = f[0]-a[0],(f[2]-f[1])-(a[2]-a[1]),f[3]-a[3]
        assert abs(diff[0]+diff[1]-diff[2])<=1e-10
        print('change',*key,*(f'{z:.12f}' for z in diff),int(a[4]*f[4]<0),int(a[5]*f[5]<0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(__file__).with_name('full_cross.txt'))
