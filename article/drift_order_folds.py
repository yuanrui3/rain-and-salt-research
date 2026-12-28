"""Cross the frozen fold assignments with four specified normal arithmetic paths."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from statistics import median
import sys
from unittest.mock import patch
import numpy as np
from drift_order_arithmetic import HERE,MODES,SCALE,normalize

PLAN = '15bc40f761938b2514654e09677b28a7a48b6b7797f848a134980e7a853188e7'
FOLDS = HERE.parent/'fold-choice'
sys.path.insert(0,str(FOLDS))
import score

PATHS = ('base',*MODES)
S = score.base.S


def check_archive(text):
    expected = (FOLDS/'scores.txt').read_text().splitlines()
    actual = text.splitlines()
    assert len(actual)==len(expected)==166 and actual[0]==expected[0]
    for line,truth in zip(actual[1:],expected[1:],strict=True):
        row,target = line.split(),truth.split()
        assert len(row)==7 and row[:3]==target[:3] and row[-1]==target[-1]
        np.testing.assert_allclose(list(map(float,row[3:6])),list(map(float,target[3:6])),
                                   rtol=0,atol=1.01e-9)


def predictions():
    original = score.fit
    captured = []
    def collect(x,ref,folds):
        states = original(x,ref,folds)
        captured.append((states.copy(),ref.copy()))
        return states
    with patch.object(score,'fit',collect),redirect_stdout(StringIO()) as log:
        score.run()
    check_archive(log.getvalue())
    assert len(captured)==33 and score.base.ARMS==('main','both')
    lines = log.getvalue().splitlines()[1:]
    for k,(states,ref) in enumerate(captured):
        flags = [line.split()[-1] for line in lines[5*k:5*k+5]]
        gate = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
        frost = S.packed(states)[...,2]/255.
        mask = np.broadcast_to(np.tile(gate,(1,2)),frost.shape)
        x = S.material(frost,mask,'neural')[...,:3]
        assert x.shape==(2,164,4,16,3)
        yield k,x,flags


def paths(x):
    yield 'base',x
    y = np.rint(x.astype(np.float16).astype(np.float64)*SCALE).astype(np.int64)
    for name in MODES:
        yield name,normalize(y.T,name).T


def rms(x):
    delta = (x[:,:,2]-x[:,:,3])-(x[:,:,0]-x[:,:,1])
    return np.sqrt(np.mean(np.sum(delta*delta,axis=-1),axis=(1,2)))


def describe(a,b,flags):
    direction = score.base.sign(b-a)
    return a,b,b-a,direction,int(flags[:2]==['L','H'] and direction=='H')


def main():
    assert __debug__ and sha256((HERE/'DriftOrderFoldsPlan.md').read_bytes()).hexdigest()==PLAN
    results = {}
    print('assignment path main both gap direction joint')
    for k,x,flags in predictions():
        for name,v in paths(x):
            row = describe(*rms(v),flags)
            if name=='base':
                assert row[3]==flags[2]
            print(k,name,*(f'{z:.14e}' for z in row[:3]),*row[3:])
            results[k,name] = row
    print('path LL LT LH TL TT TH HL HT HH joint_changed min median max')
    for name in MODES:
        pairs = [(results[k,'base'],results[k,name]) for k in range(1,33)]
        counts = Counter(a[3]+b[3] for a,b in pairs)
        diffs = [abs(a[2]-b[2]) for a,b in pairs]
        print(name,*(counts[i+j] for i in 'LTH' for j in 'LTH'),
              sum(a[4]!=b[4] for a,b in pairs),
              *(f'{z:.10e}' for z in (min(diffs),median(diffs),max(diffs))))


if __name__=='__main__':
    main()
