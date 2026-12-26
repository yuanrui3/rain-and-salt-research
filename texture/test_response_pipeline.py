"""An end-to-end check with invented record streams and a simple scalar map."""
from pathlib import Path
from tempfile import TemporaryDirectory
from json import dumps
from types import SimpleNamespace
import numpy as np
from response_study import run_cases,TILES,CHANNELS,STEPS,ENCODINGS
from response_report import report
from check_response import parse


def targets(f,phase):
    return np.broadcast_to([0.,0.,1.,0.],(f.size,64,4))


def predictions(phase,keys,metadata,blobs,f):
    for method,sign in zip(ENCODINGS,(1,-1)):
        value = targets(f,phase).copy()
        value[:,:,3] = f.reshape(-1,1) if sign==1 else .5
        yield method,(value,value.copy(),(0,0))


def branch(x):
    return x.reshape(-1,4,64,x.shape[-1]).transpose(0,2,1,3)


adapter = SimpleNamespace(
    contrast=SimpleNamespace(interaction=lambda f:f[:,0,1]-f[:,0,0]-f[:,1,1]+f[:,1,0]),
    reference=lambda p:np.zeros((31,1,1,4)),
    take=lambda _:targets(np.zeros(16),0)[...,[0,1,3]],
    second_target=targets,target=targets,encode_set=lambda *args:(None,None),
    predictions=predictions,branch=branch,CHANNELS={'normal':slice(None,3),'roughness':slice(3,4)})


with TemporaryDirectory() as td:
    root = Path(td)
    forecasts,known,repairs = {},{},{}
    for step,delta,file in [(2,.5,'finer.jsonl'),(10,.25,'pairs.jsonl')]:
        forecasts[step] = np.tile([[0.,delta],[0.,0.]],(512,1,1))
        with (root/file).open('w') as fh:
            for i in range(512):
                for order in (0,1):
                    seq = [[0]*5+[1-order],[0]*5+[order],[0]*6]
                    arms = [0.,*forecasts[step][i,order]]
                    print(dumps([i,'train',0.,seq,[arms]]),file=fh)
        for phase in (*TILES,'mean'):
            for method in ENCODINGS:
                known[step,'normal',phase,method] = (0.,0.)
                known[step,'roughness',phase,method] = (delta**2/4,delta**2) if method=='full' else (.25,0.)
                if phase!='mean':
                    repairs[step,phase,method] = (0,0)
    prior = '\n'.join(f'{s} {c} {t} {m} {E} {I} {I-4*E}' for (s,c,t,m),(E,I) in known.items())
    got = parse(report(run_cases(adapter,root,forecasts,known,repairs)),prior)
    for step in STEPS:
        assert got[step,'normal'][1:]==(0,0,'tie')
        assert got[step,'roughness'][1:]==(8,0,'lower')
        row = got[step,'roughness'][0]['mean','full']
        d = forecasts[step][0,0,1]
        assert row==(d*d/4,d*d,d*d,0.,d*d/2,d*d/4)
    forecasts[2] = forecasts[2][:,::-1,::-1]
    try:
        run_cases(adapter,root,forecasts,known,repairs)
    except AssertionError:
        pass
    else:
        raise AssertionError('Permuted weather/action stream accepted')
print('PASS invented 512-night streams, two steps, two channels, eight tiles and raw label reversal')
