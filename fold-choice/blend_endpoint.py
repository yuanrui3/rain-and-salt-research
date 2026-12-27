"""Endpoint and contrast errors at the previously selected shared mixture."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import numpy as np
from endpoint_identity import terms
from vector_gap import fd,S,close

ROOT=Path(__file__).parent
NAMES=('rough','normal')


def selected():
    lines=(ROOT/'shared-blend.txt').read_text().splitlines()
    assert lines[1]=='fit 18027 0 main'
    w,r,n=map(float,lines[-1].split()[1:])
    assert 0<w<1
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=fd.study.inputs()
    np.testing.assert_array_equal(fold,next(fd.score.assignments())[1])
    with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,18027)):
        state=fd.score.fit(x,ref,fold)[list(fd.base.ARMS).index('main')]
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    target=fd.study.material(packed[...,2],gate,'reference')
    assert target.shape==(164,2,16,4)
    def render(q):
        p=fd.study.material(S.packed(q)[...,2],np.tile(gate,(1,2)),'neural')
        return p.reshape(164,2,2,16,4)
    fitted=render(state)
    mix=((1-w)*fitted[:,0]+w*fitted[:,1])[:,None]
    unit=mix.copy()
    lens=np.linalg.norm(mix[...,:3],axis=-1)
    assert lens.min()>0
    unit[...,:3]/=lens[...,None]
    close(np.linalg.norm(target[...,:3],axis=-1),1.)
    close(np.linalg.norm(unit[...,:3],axis=-1),1.)
    for p in [mix,unit]:
        close(p[:,0][gate==0],target[gate==0])
    return target,dict(coarse=render(controls['coarse']),fitted=fitted,mix=mix,unit=unit),[w,r,n],(1-lens).max()


def measure(p,target):
    vals=[]
    for cols in [slice(3,4),slice(0,3)]:
        pred=p[...,cols]
        truth=target[:,None,...,cols]
        a,b=(pred[:,:,j]-truth[:,:,j] for j in (0,1))
        endpoint,center,contrast=terms(a,b)
        delta=(pred[:,:,0]-pred[:,:,1])-(truth[:,:,0]-truth[:,:,1])
        close(np.linalg.norm(delta,axis=-1),np.sqrt(contrast))
        wet,dry=(np.linalg.norm(v,axis=-1).mean() for v in (a,b))
        vals.append([wet,dry,(wet+dry)/2,np.sqrt(contrast).mean(),
                     *[np.sqrt(v.mean()) for v in (endpoint,center,contrast)]])
    return np.array(vals)


def run():
    target,states,record,deficit=selected()
    results={key:measure(val,target) for key,val in states.items()}
    close(results['mix'][:,3],record[1:])
    old=(fd.base.P/'weather.txt').read_text().splitlines()
    row,=[r.split() for r in old if r.startswith('errors coarse average ')]
    close(results['coarse'][:,2:4],np.array(row[7:11],float).reshape(2,2))
    rows=(ROOT/'blend.txt').read_text().splitlines()
    for j,name in enumerate(NAMES):
        row,=[r.split() for r in rows if r.startswith('18027 0 main '+name+' ')]
        close(results['fitted'][j,3],float(row[4]))
    print('weight',f'{record[0]:.14f}','max_deficit',f'{deficit:.16f}')
    print('method channel wet dry joint contrast rms_endpoint rms_center rms_contrast')
    for key,values in results.items():
        for name,v in zip(NAMES,values,strict=True):
            print(key,name,*(f'{z:.16f}' for z in v))
    print('method baseline channel wet dry joint contrast')
    for key in ['mix','unit']:
        for other in ['coarse','fitted']:
            for name,v in zip(NAMES,results[key]-results[other],strict=True):
                print(key,other,name,*map(fd.base.sign,v[:4]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
