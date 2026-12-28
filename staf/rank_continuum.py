"""Enclose a continuous input extension of one registered design."""
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from rank_bounds import Q,up,constant as C,add,neg,mul,inv,root,clamp,expbox,tanh,logbox,tests
from rank_time import panels
from rank_envelope import envelopes,gap

POSITIONS = (3,4,6,21,40,41,53)
SITES = tuple(sorted({p//4 for p in POSITIONS}))


def affine(inputs,weights,bias):
    v = bias*Q
    w = v
    for (lo,hi),c in zip(inputs,weights,strict=True):
        if c>=0:
            v += lo*c
            w += hi*c
        else:
            v += hi*c
            w += lo*c
    return v//Q,up(w)


def parameters(model):
    def exact(x):
        a,b = C(float(x))
        assert a==b
        return a
    return [[(tuple(map(exact,col)),exact(b)) for col,b in zip(model['w'+i].T,model['b'+i],strict=True)]
            for i in '123']


def correction(features,f,net,directions):
    state = add(mul(C(2),f),C(-1))
    if net:
        values = features+[state]
        for j,layer in enumerate(net):
            values = [affine(values,w,b) for w,b in layer]
            if j<2:
                values = [tanh(v) for v in values]
        return values
    weights = list(map(C,('.44','-.32','.18','.26')))
    height = C(0)
    slope = [C(0),C(0)]
    for i,w in enumerate(weights):
        height = add(height,mul(features[4+i],w))
        for k in (0,1):
            slope[k] = add(slope[k],mul(mul(features[i],w),directions[i][k]))
    ridge = tanh(add(mul(C('3.2'),height),mul(C('.9'),state)))
    scale = add(C('1.38'),neg(mul(C('.73'),mul(ridge,ridge))))
    rough = add(mul(C('.68'),ridge),mul(C('.22'),mul(features[6],features[0])))
    return [mul(x,scale) for x in slope]+[rough]


def material(features,f,net,directions):
    x,y,z = [mul(f,clamp(r,-3*Q//2,3*Q//2)) for r in correction(features,f,net,directions)]
    a,b = mul(C('.14'),x),mul(C('.14'),y)
    length = inv(root(add(C(1),add(mul(a,a),mul(b,b)))))
    r = clamp(add(C('.09'),add(mul(C('.42'),f),mul(C('.16'),z))),C('.04')[0],Q)
    power = add(mul(C(2),inv(mul(r,r))),C(-2))
    return (mul(a,length),mul(b,length),length,power)


def response(mat,k):
    x,y,z,power = mat
    side = (x,neg(x),y,neg(y))[k]
    beam = mul(C('.2'),add(mul(C(3),side),mul(C(4),z)))
    cosine = mul(add(side,mul(C(3),z)),inv(root(C(10))))
    # Actual cosine is a dot product of two unit vectors.
    assert beam[0]>0 and cosine[0]>=Q//2
    lobe = expbox(mul(power,logbox((cosine[0],min(Q,cosine[1])))))
    a,b = mul(beam,add(C('.3'),mul(C('.5'),lobe)))
    assert 0<a<=b and 101*b<100*Q
    return a,b


def codes(mat,k):
    a,b = response(mat,k)
    return (255*99*a+50*Q)//(100*Q),(255*101*b+50*Q)//(100*Q)


def extent(r):
    scale = mul(C('.85'),C(float(r)))
    return mul(scale,expbox((-up(1155*Q,72000),up(1155*Q,72000))))


def enclose(f,features,net,directions,grid):
    count = depth = unresolved = 0
    result = grid.copy()
    queue = [(f,0,POSITIONS)]
    while queue:
        box,level,keys = queue.pop()
        count += 1
        depth = max(level,depth)
        mats = {s:material(features[s],box,net,directions) for s in sorted({p//4 for p in keys})}
        todo = []
        for p in keys:
            a,b = codes(mats[p//4],p%4)
            if grid[p,0]<=a and b<=grid[p,1]:
                continue
            if level>=12:
                result[p] = min(result[p,0],a),max(result[p,1],b)
                unresolved += 1
            else:
                todo.append(p)
        if todo:
            lo,hi = box
            mid = (lo+hi)//2
            queue.extend([((lo,mid),level+1,todo),((mid,hi),level+1,todo)])
    assert count<=8192
    return result,count,depth,unresolved


def main():
    tests()
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    from materials.ice import _features,DIRECTIONS,evaluate
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    params = parameters(model)
    directions = [[C(float(x)) for x in row] for row in DIRECTIONS]
    grid = envelopes(panels())[0]
    out = grid.copy()
    total = leaves = peak = 0
    for s in range(16):
        uv = study['UV']
        feats = _features(uv,np.zeros(16),s)
        features = [[C(float(v)) for v in row[:8]] for row in feats]
        for h,k in product(range(2),range(6)):
            f = extent(rime[k//2,h])
            idx = 6*s+k
            result,n,depth,wide = enclose(f,features,params if k%2 else None,directions,grid[h,idx])
            out[h,idx] = result
            total += n
            leaves += wide
            peak = max(peak,depth)
            dense = np.linspace(f[0]/Q,f[1]/Q,129)
            mode = 'neural' if k%2 else 'reference'
            mat = evaluate(np.tile(uv,(129,1)),np.repeat(dense,16),s,1,model,mode)
            image = study['shade'](mat).reshape(129,64)[:,POSITIONS]
            assert np.all(np.floor(.5+255*.99*image)>=result[list(POSITIONS),0])
            assert np.all(np.floor(.5+255*1.01*image)<=result[list(POSITIONS),1])
    delta = gap(out,POSITIONS).max(axis=2)
    for i,j in product(range(96),repeat=2):
        overlap = all(max(out[0,i,p,0],out[1,j,p,0])<=min(out[0,i,p,1],out[1,j,p,1]) for p in POSITIONS)
        assert overlap==(delta[i,j]<=0)
    print('positions',*POSITIONS)
    print('evaluations',total,'max_depth',peak,'outlying_leaf_coordinates',leaves)
    print('widened_coordinates',np.any(out!=grid,axis=3).sum(),'of',192*len(POSITIONS))
    print('unresolved_pairs',int((delta<=0).sum()),'of',delta.size,'minimum_gap',delta.min())


if __name__=='__main__':
    main()
