"""Rebuild out-of-fold predictions and all reported means using a centered SVD."""
from itertools import combinations_with_replacement
from pathlib import Path
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'materials'))
from ice import evaluate, load_model
from model import independent


def read(path):
    weather, arrival, label, order = [], [], [], []
    with path.open() as data:
        for i in range(512):
            for _ in range(2):
                key, split, temp, blocks, states = json.loads(next(data))
                assert (key, split) == (i, 'train')
                a, b, end = blocks
                wet, cold = sorted([a,b], key=lambda event: -event[5])
                order.append(1 if a == wet else -1)
                weather.append([temp, *wet, *cold, *end])
                arrival.append(states[0][0])
                label.append(states[0][1:])
    assert order == [1,-1]*512
    return tuple(map(np.array, (weather, arrival, label, order)))


def solve(inputs, targets, train, test):
    avg = inputs[train].mean(0)
    scale = np.sqrt(np.mean((inputs[train]-avg)**2, axis=0))
    x = (inputs-avg)/np.where(scale < 1e-10, 1., scale)
    design = np.column_stack([x]+[x[:,i]*x[:,j] for i,j in combinations_with_replacement(range(21), 2)])
    offset = design[train].mean(0)
    center = targets[train].mean(0)
    u, sigma, vt = np.linalg.svd(design[train]-offset, full_matrices=False)
    w = vt.T @ ((sigma/(1+sigma**2))[:,None] * (u.T @ (targets[train]-center)))
    return np.clip((design[test]-offset) @ w + center, 0., 1.)


def estimate(mode, w, z, y, order):
    if mode == 'true':
        return y, np.zeros(512, bool)
    if mode == 'persist':
        return np.column_stack((z,z)), np.zeros(512, bool)
    prediction = np.empty_like(y)
    ties = np.empty(512, bool)
    for fold in range(4):
        # Each group of 16 nights supplies four test nights per fold.
        nights = np.arange(512).reshape(32,4,4)[:,fold,:].ravel()
        test = np.column_stack((2*nights, 2*nights+1)).ravel()
        train = np.setdiff1d(np.arange(1024), test)
        flag = order if mode == 'full' or mode.startswith('ordered') else np.zeros(1024)
        value = z
        if mode.startswith('adaptive'):
            cuts, _ = independent(z[train].reshape(-1,2), int(mode[-1]))
            edges = np.r_[0.,cuts,1.]
            value = ((edges[1:]+edges[:-1])/2)[np.digitize(z,cuts)]
        elif mode.startswith(('uniform', 'ordered')):
            n = 2**(int(mode[-1]) - int(mode.startswith('ordered')))
            value = (np.clip(np.floor(n*z),0,n-1)+.5)/n
        x = np.column_stack((w,value,flag))
        ties[nights] = np.all(x[test[::2]] == x[test[1::2]],axis=1)
        prediction[test] = solve(x,y,train,test)
    return prediction, ties


def render(values, mode):
    rng = np.random.default_rng(8261)
    output = np.empty((1024, 2, 64, 4))
    weights = load_model()
    for j in range(4):
        uv = np.array([[(x+rng.random())/8, (y+rng.random())/8]
                       for x in range(8) for y in range(8)])
        ids = np.arange(1024)//2 % 4 == j
        for a in (0,1):
            frost = values[ids,a]
            image = evaluate(np.tile(uv,(len(frost),1)),np.repeat(frost,64),100+j,1.,weights,mode)
            output[ids,a] = image.reshape(-1,64,4)
    return output


def audit():
    report = (HERE/'results.txt').read_text().splitlines()
    checked = 0
    for step, name in [('2','finer.jsonl'), ('10','pairs.jsonl')]:
        w, z, y, order = read(HERE.parent/name)
        target = render(y,'reference')
        truth = (y[:,1]-y[:,0]).reshape(-1,2)
        for line in report:
            if not line.startswith(step+' '):
                continue
            tokens = line.split()
            pred, ties = estimate(tokens[1], w, z, y, order)
            error = pred-y
            response = (error[:,1]-error[:,0]).reshape(-1,2)
            diff = render(pred,'neural')-target
            change = diff[:,1]-diff[:,0]
            rough = abs(change[:,:,3]).reshape(512,2,64).mean(axis=(0,2))
            normal = np.sqrt((change[:,:,:3]**2).sum(-1)).reshape(512,2,64).mean(axis=(0,2))
            floor = abs(truth[ties,1]-truth[ties,0]).sum()/1024
            actual = [ties.sum(), abs(error).mean(), abs(response).mean(),
                      abs(response[:,1]-response[:,0]).mean(), rough.mean(), normal.mean(),
                      floor, *rough, *normal]
            np.testing.assert_allclose(actual, list(map(float,tokens[2:])), atol=1e-9, rtol=0)
            checked += 1
    assert checked == 20
    print('PASS independent feature construction, centered SVD and 20 aggregate score rows')


if __name__ == '__main__':
    audit()
