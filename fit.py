"""Compare fixed-horizon predictors on paired synthetic frost histories."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

data = Path(sys.argv[1])
records = [json.loads(line) for line in data.read_text().splitlines()]
assert len(records) == 1536
groups = np.array([r[0] for r in records])
splits = np.array([r[1] for r in records])
assert np.array_equal(groups, np.repeat(np.arange(768), 2))
for a, b in zip(records[::2], records[1::2]):
    assert a[:3] == b[:3] and a[3] == [b[3][1], b[3][0], b[3][2]]
    assert a[3][0][-1] > 0 and a[3][1][-1] == 0
    assert a[3][2][-1] == 0

train = splits == 'train'
y, coarse = np.array([r[4] for r in records]).transpose(1, 0, 2)
assert np.isfinite(y).all() and np.all((0 <= y) & (y <= 1))
order = np.array([r[3][0][-1] > 0 for r in records], dtype=int)
# Canonicalize the two event blocks by temperature for the unordered model.
# All forcing samples and durations are retained. Only order is hidden.
x = np.array([[r[2]] + sum(sorted(r[3][:2],key=lambda block:block[1]) + [r[3][2]],[]) for r in records])
assert np.array_equal(x[::2], x[1::2])
preds = {'training mean': np.tile(y[train].mean(0),(len(y),1)),
         'one bit only': np.stack([y[train & (order==i)].mean(0) for i in range(2)])[order]}
def learn(x):
    # Full-batch Adam, 32 hidden tanh units, three separate coverage outputs.
    # Same fixed settings, model width, initial seed and epochs for each fit.
    x = (x-x[train].mean(0))/np.maximum(x[train].std(0),1e-8)
    rng = np.random.default_rng(205)
    w = [rng.normal(0,.20,(x.shape[1],32)),np.zeros(32),rng.normal(0,.15,(32,3)),np.zeros(3)]
    m,v = [np.zeros_like(p) for p in w],[np.zeros_like(p) for p in w]
    a,b = x[train], y[train]
    for t in range(1,401):
        h = np.tanh(a@w[0]+w[1])
        pred = 1/(1+np.exp(-(h@w[2]+w[3])))
        d = (pred-b)/len(a)   # soft-label binary cross entropy
        back = (d@w[2].T)*(1-h*h)
        for i,g in enumerate((a.T@back,back.sum(0),h.T@d,d.sum(0))):
            m[i] = .9*m[i]+.1*g
            v[i] = .999*v[i]+.001*g*g
            w[i] -= .009*(m[i]/(1-.9**t))/(np.sqrt(v[i]/(1-.999**t))+1e-8)
    return 1/(1+np.exp(-(np.tanh(x@w[0]+w[1])@w[2]+w[3])))
preds['unordered MLP'] = learn(np.c_[x,np.zeros(len(x))])
preds['order-aware MLP'] = learn(np.c_[x,order])
preds['60 s physics'] = coarse
assert np.array_equal(preds['unordered MLP'][::2],preds['unordered MLP'][1::2])
def gap(z):
    return z[::2]-z[1::2]
def fmt(z):
    return ' '.join('%8.4f'%a for a in z)
print('Inputs', hashlib.sha256(data.read_bytes()).hexdigest(), 'NumPy',np.__version__)
print('Absolute errors in [0,1] visual intensity against a 10 s simulation.')
print('Columns in each triplet are arrival, three more minutes parked, three minutes idling.')
for split in ['test','longer']:
    ix = splits==split
    true = y[ix]
    assert len(true)==256
    print('\n'+split,'128 pairs')
    print('Mean absolute order gap    ',fmt(abs(gap(true)).mean(0)))
    print('Pairs with gap >0.2        ',(abs(gap(true))>.2).sum(0))
    print('MAE floor without order    ',fmt(abs(gap(true)).mean(0)*.5))
    print('Model                   Absolute error             Order gap error           Change due to idling error')
    for name,pred in preds.items():
        err = pred[ix]-true
        print('%-22s'%name,fmt(np.abs(err).mean(0)),fmt(abs(gap(err)).mean(0)),fmt([abs(err[:,1]-err[:,2]).mean()]))
    print('Shortcut check for predicting larger intensity from wet-first order')
    print('Counts for opposite sign (< -0.2) ',(gap(true)<-.2).sum(0))
    # Paired bootstrap. Never treat the two permutations as independent samples.
    def err(key):
        return abs(preds[key][ix,-1]-true[:,-1]).reshape(-1,2).mean(1)
    draws = np.random.default_rng(19).integers(0,128,(5000,128))
    for base in ['unordered MLP','one bit only','60 s physics']:
        delta = err(base)-err('order-aware MLP')
        print('Idle MAE difference vs',base,'(positive favors ordered model)',fmt([delta.mean(),*np.quantile(delta[draws].mean(1),[.025,.975])]))

if len(sys.argv)>2:
    # Predetermined prefix of test split, both orders. A render probe only.
    samples = [[int(groups[i]),int(order[i]),*map(float,[y[i,2],preds['unordered MLP'][i,2],
                preds['order-aware MLP'][i,2]])] for i in np.flatnonzero(splits=='test')[:16]]
    Path(sys.argv[2]).write_text(json.dumps(samples,indent=1)+'\n')
