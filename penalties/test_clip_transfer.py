"""Recompute the clipped comparisons from scalar material and independent lights."""
from test_patch_drift import inputs,load_model,response,scalar,np,Path


def verify(report,article):
    g,c,records = inputs()
    model = load_model()
    ref = response(scalar(model,'reference',100),c,g,'float')
    ref = np.tile(ref,(1,2,1,1))
    gate = np.tile(g.reshape(-1,2),(1,2)).ravel()
    u = scalar(model,'neural',100)
    fields = {k:response(u,x,gate,'float') for k,x in records.items()}
    rows = iter(report.splitlines())
    tables = np.zeros((3,3,3),dtype=int)
    for j,angle in enumerate((5,15,30,60)):
        sl = slice(1+8*j,9+8*j)
        prev = {}
        for gain in ('linear','0.0625','0.25','1','4','16','64'):
            cap = np.inf if gain=='linear' else 1/float(gain)
            scores = {}
            for arm,field in fields.items():
                y,t = field[...,sl],ref[...,sl]
                residual = np.clip(y,0,cap)-np.clip(t,0,cap)
                w,d,a,b = residual.transpose(1,0,2,3)
                contrast = np.stack((w-d,a-b))
                drift = contrast[1]-contrast[0]
                values = np.array([np.linalg.norm(v)/np.sqrt(v.size) for v in (drift,contrast,residual)])
                scores[arm] = values
                active = abs(drift)>1e-10
                if gain=='linear':
                    prev[arm] = active
                counts = [int(z.sum()) for z in (y>=cap,t>=cap,prev[arm]&~active,active&~prev[arm])]
                row = next(rows).split()
                assert row[:3]==[str(angle),gain,arm]
                np.testing.assert_allclose(values,list(map(float,row[3:6])),rtol=0,atol=3e-10)
                assert counts==list(map(int,row[6:]))
                if angle==15 and gain in ('linear','64'):
                    method = {'both':'Higher','main':'Lower','coarse':'Coarse solver'}[arm]
                    label = 'Linear' if gain=='linear' else 'Gain 64 with ceiling'
                    cells = ['0' if x==0 else '%.2f'%(1e6*x) for x in values]
                    assert '| '+' | '.join([label,method,*cells])+' |' in article
            gap = scores['both']-scores['main']
            ranks = np.where(abs(gap)<=1e-10,1,np.where(gap>0,2,0))
            if gain=='linear':
                before = ranks
            else:
                for channel in range(3):
                    tables[channel,before[channel],ranks[channel]] += 1
    for key,matrix in zip(('drift','contrast','endpoint'),tables):
        assert next(rows).split()==[key,*map(str,matrix.ravel())]
    assert not list(rows)


if __name__=='__main__':
    root = Path(__file__).parent
    verify((root/'clip-transfer.txt').read_text(),(root/'ClipTransfer.md').read_text())
