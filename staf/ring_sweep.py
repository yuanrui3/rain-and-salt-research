"""Known and unknown capture directions for the fixed weather-order fixture."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np

HERE = Path(__file__).resolve().parent
EPS = 1e-11
KEYS = ('SS','FF','RR','FR','RF')


def collect(study,instance):
    uv = study['UV']
    model = study['load_model']()
    rime = study['observations']()
    assert rime.shape==(3,5,2)
    out = []
    for mode in ('reference','neural'):
        material = np.stack([study['evaluate'](uv,.85*r,instance,1,model,mode)
                             for r in rime.flat]).reshape(3,5,2,16,4)
        frame = study['shade'](material)
        result = study['measure'](frame,study['CLOCKS'])
        independent = np.empty_like(result)
        wrong = np.empty_like(result[:,2])
        for slot in range(4):
            for k,lamp in enumerate((slot,slot,3-slot)):
                index = 0 if k==0 else slot+1
                sample = frame[:,index,:,:,lamp]
                independent[:,k,:,:,lamp] = sample
                if k==2:
                    wrong[:,:,:,slot] = sample
        np.testing.assert_array_equal(result,independent)
        assert np.max(abs(wrong-result[:,2]))>EPS
        if instance==0:
            check_scalar(mode,result,uv)
        out.append(result)
    # history, sweep, schedule, material, UV, physical lamp
    return np.stack(out,axis=0).transpose(3,2,1,0,4,5).reshape(2,3,6,64)


def check_scalar(mode,values,uv):
    scalar = runpy.run_path(str(HERE.parent/'acquisition/verify.py'))['brightness']
    for i,schedule in enumerate(('one','four','truth')):
        for k,direction in enumerate((0,1,-1)):
            for j,point in enumerate(uv):
                for lamp in range(4):
                    t = 120+direction*35*(2*lamp-3)
                    a,b = [scalar(point,mode,h,schedule,lamp,t) for h in (True,False)]
                    x,y = values[i,k,:,j,lamp]
                    assert max(abs(x-a),abs(y-b),abs((x-y)-(a-b)))<EPS


def separation(a,b):
    assert min(a.min(),b.min())>0
    logs = np.log(a)-np.log(b)
    value = np.tanh(np.ptp(logs)/4)
    ratios = a/b
    hi,lo = np.sqrt(ratios.max()),np.sqrt(ratios.min())
    assert abs(value-(hi-lo)/(hi+lo))<EPS
    exact = [F(float(x))/F(float(y)) for x,y in zip(a,b,strict=True)]
    assert (value>.01)==(max(exact)*99**2>min(exact)*101**2)
    return value


def sweep(ab,ba):
    records = {}
    for name in KEYS:
        i,j = ('SFR'.index(c) for c in name)
        records[name] = [separation(x,y) for x,y in product(ab[i],ba[j])]
        assert len(records[name])==36
    values = [min(records[k]) for k in KEYS]
    free = min(min(records[k][pair] for k in KEYS[1:]) for pair in range(36))
    assert free==min(values[1:])
    choices = ','.join(k for k,s in zip(KEYS[1:],values[1:]) if abs(s-free)<=EPS)
    return [*values,free],choices


def main():
    study = runpy.run_path(str(HERE.parent/'acquisition/study.py'))
    prior = (HERE/'ring-phase.txt').read_text().splitlines()[1:-2:2]
    assert len(prior)==16
    print('instance',*KEYS,'free minimizing-sweeps')
    table = []
    for i,old in enumerate(prior):
        row,choices = sweep(*collect(study,i))
        assert old.split()[:2]==[str(i),'4']
        assert abs(row[0]-float(old.split()[2]))<6e-11
        print(i,*('%.12f'%x for x in row),choices)
        table.append(row)
    base = np.array(table)[:,0]
    print('clock pass gained lost max-absolute-change first')
    for key,x in zip((*KEYS,'free'),np.array(table).T,strict=True):
        shift = abs(x-base)
        print(key,int(sum(x>.01)),int(sum((x>.01)&(base<=.01))),
              int(sum((x<=.01)&(base>.01))),'%.12f'%max(shift),int(shift.argmax()))


if __name__=='__main__':
    main()
