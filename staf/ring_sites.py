"""Paired synthetic material readings at matched UVs and a single instant."""
from pathlib import Path
import math,runpy
import numpy as np


def threshold(a,b,fixed=False):
    assert np.min(a)>0 and np.min(b)>0
    if fixed:
        answer = np.max(abs(a-b)/(a+b))
    else:
        ratio = np.sqrt(a/b)
        answer = (ratio.max()-ratio.min())/(ratio.max()+ratio.min())
    l,h = 0.,1.
    for _ in range(50):
        e = (l+h)/2
        lo = np.max((a-a*e)/(b+b*e))
        hi = np.min((a+a*e)/(b-b*e))
        if (lo<=1<=hi if fixed else lo<=hi):
            h = e
        else:
            l = e
    assert abs(answer-h)<1e-11
    return answer


def scores(a,b):
    site = max(threshold(x,y) for x,y in zip(a,b,strict=True))
    block = threshold(a,b)
    fixed = threshold(a,b,True)
    assert site<=block+1e-11 and block<=fixed+1e-11
    return np.array([fixed,block,site])


def signals(study,mat):
    z,r = mat[:,2],mat[:,3]
    vertical = z*(.3+.5*z**(2/r**2-2))
    panel = np.column_stack([study['shade'](mat),vertical])
    for row,(x,y,height,rough) in zip(panel,mat,strict=True):
        for found,side in zip(row,[x,-x,y,-y,None],strict=True):
            beam = height if side is None else (3*side+4*height)/5
            cosine = height if side is None else (side+3*height)/math.sqrt(10)
            assert min(beam,cosine)>0
            lobe = math.exp(2*(1-rough**2)/rough**2*math.log(cosine))
            assert abs(found-beam*(.3+.5*lobe))<1e-11
    return panel


def run():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    assert rime.shape==(3,2) and len(study['UV'])==16
    counts = np.zeros(3,dtype=int)
    print('schedule history tilt qualified fixed4 shared4 site4 fixed5 shared5 site5')
    for label,values in zip(('one','four','continuous'),rime,strict=True):
        for name,r in zip(('AB','BA'),values,strict=True):
            u,v = [study['evaluate'](study['UV'],.85*r,0,1,model,key)
                   for key in ('reference','neural')]
            tilt = np.maximum(np.linalg.norm(u[:,:2],axis=1),np.linalg.norm(v[:,:2],axis=1))<=.1
            low,high = np.sort(np.stack([u[:,3],v[:,3]]),axis=0)
            eligible = tilt&(low>=.2)&(low<=.4)&(high>=.6)&(high<=.8)
            a,b = signals(study,u),signals(study,v)
            four,five = scores(a[:,:4],b[:,:4]),scores(a,b)
            assert np.all(five>=four-1e-11)
            counts += five>four+1e-11
            print(label,name,tilt.sum(),eligible.sum(),*('%.10f'%x for x in (*four,*five)))
    print('strict increases',*counts)


if __name__=='__main__':
    run()
