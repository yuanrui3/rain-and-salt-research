"""Direct common-reference replay of the two archived uniform maximizers."""
from coupled_audit_joint import HERE,sha256,F,MODES,stored
import run
import numpy as np

PLAN='7cffc2cff1edafc910b6abd01294ba8c3d32bbefdb92e5bf466011536f278f95'

def certificate(source,lines):
    pos,=[i for i,r in enumerate(lines) if r.startswith(source+' 10s ')]
    row=lines[pos].split()
    tag,digits=lines[pos+1].split()
    assert tag=='assignment' and row[2]=='0' and lines[pos+3:pos+5]==['adjusted','feasible']
    labels=np.array(list(map(int,digits)))
    assert sorted(labels)==sorted([0,1,2,3]*32)
    return labels,F(row[4])

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditCommonPlan.md').read_bytes()).hexdigest()==PLAN
    grid=stored(512)
    lines=(HERE/'coupled-audit-quota.txt').read_text().splitlines()
    with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as raw:
        mask=raw['split']=='test'
        assert np.array_equal(raw['group'][mask],np.repeat(np.arange(512,640),2))
        assert np.array_equal(raw['wet_first'][mask],np.tile([True,False],128))
        data={k:raw[k][mask,1:].reshape(128,2,2) for k in ('stream','coarse','fine')}
    model=run.load_model()
    print('assignment analytic neural joint')
    for source in MODES:
        labels,maximum=certificate(source,lines)
        target=run.surface(data['fine'],labels,'reference',model)
        assert target.shape==(128,2,2,64,4)
        result=[]
        for mode in MODES:
            def score(key):
                pred=run.surface(data[key],labels,mode,model)
                return run.errors(pred,target)[:,3]
            delta=score('stream')-score('coarse')
            saved=grid[mode][np.arange(128),1,labels]
            np.testing.assert_allclose(delta,saved,atol=1e-12,rtol=0)
            exact=sum(map(F,saved.tolist()))/128
            if mode==source:
                assert exact==maximum
            assert abs(float(exact)-delta.mean())<=1e-12
            result.append(exact)
        print(source,*(f'{float(x):.12f}' for x in result),int(min(result)>F(1,10**12)))

if __name__=='__main__':
    main()
