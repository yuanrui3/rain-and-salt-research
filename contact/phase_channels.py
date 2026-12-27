"""Site recovery from one or multiple signed material differences."""
from itertools import product,combinations
from fractions import Fraction
import sys
import numpy as np
import hidden_phase as hp
sys.path.insert(0,str(hp.ROOT/'materials'))
from ice import evaluate


def tables():
    uv = np.array(list(product((1,3,5,7),repeat=2)))/8
    near = np.zeros(4,int)
    ties = np.zeros(4,int)
    for seed in range(100,104):
        fields = evaluate(np.tile(uv,(38,1)),np.repeat(np.arange(109,147)/255,16),seed,1)
        assert np.isfinite(fields).all() and (abs(fields)<=1).all() and (fields[:,3]>=0).all()
        packed = np.zeros(fields.shape,int)
        for i,row in enumerate(fields):
            for j,v in enumerate(row):
                scale = Fraction(255,2 if j<3 else 1)
                scaled = (Fraction(float(v))+int(j<3))*scale+Fraction(1,2)
                packed[i,j] = int(scaled)
                distance = abs(scaled-round(scaled))/scale
                near[j] += int(distance<=Fraction(1,10**12))
                ties[j] += int(distance==0)
        yield seed,fields,packed.reshape(38,16,4)
    print('near',near,'ties',ties)


def census(data,channels):
    signatures = {}
    for seed,packed in data.items():
        increments = np.diff(packed[:,:,channels],axis=0)
        for d in range(-16,17):
            signatures[seed,d] = increments[16+d:21+d]
    blocks = [[],[],[]]
    for a,b in combinations(signatures,2):
        unequal = (signatures[a]!=signatures[b]).any(axis=2)
        masks = tuple(map(int,unequal@(1<<np.arange(16))))
        k = 0 if a[0]==b[0] else 2 if a[1]==b[1] else 1
        for j in range(3):
            blocks[k].append((j-2,a,b,masks[j:j+3]))
    active = np.arange(65536,dtype=np.int32)
    history = []
    for label,rows in zip(hp.TASKS,blocks,strict=True):
        active = hp.eliminate(active,rows)
        history.extend(rows)
        good = set(map(int,active))
        _,n,count,first = hp.summary(good)
        print(channels,label,len(good),n,count,first,n*len(channels) if n else None)
        if not good:
            _,(a,b,walk,drops) = hp.collisions(history,tuple(range(16)))
            print('failure',a,b,walk,drops)
            for z,m in zip(walk,drops,strict=True):
                keep = np.arange(16)!=m
                assert np.array_equal(signatures[a][2+z,keep],signatures[b][2+z,keep])
        yield good


def run():
    base = list(hp.study())
    data = {seed:q for seed,_,q in tables()}
    rough = list(census(data,[3]))
    assert rough==[row[0] for row in base]
    normals = list(census(data,[0,1,2]))
    both = list(census(data,[0,1,2,3]))
    for a,b,c in zip(rough,normals,both,strict=True):
        assert a|b<=c
    return rough,normals,both


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
