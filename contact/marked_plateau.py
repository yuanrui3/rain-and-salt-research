"""Investigate depth-invariant quantized normals on the fixed registered grid."""
from itertools import product
from math import asin,dist,degrees,floor,copysign
import numpy as np
from anchor_action import scalar
from anchor_phase import replay
from marked_material import labels


def check(mode,seed):
    z = np.tile(np.arange(256)/255,221)
    x = replay.evaluate(np.repeat(replay.UV,256,axis=0),z,seed,z>0,replay.NET,mode=mode)
    normals = x[:,:3].reshape(221,256,3)
    direct = [[scalar(mode,seed,i,16*j/255)[:3] for j in range(256)] for i in range(221)]
    np.testing.assert_allclose(normals,direct,atol=1e-12,rtol=0)
    for bits,signed in product((8,10,12,16),(False,True)):
        scale = (1<<(bits-int(signed)))-1
        if signed:
            codes = np.sign(normals)*np.floor(abs(normals)*scale+.5)
            def quant(v):
                return int(copysign(floor(.5+scale*abs(v)),v))
        else:
            codes = np.floor((normals+1)/2*scale+.5)
            def quant(v):
                return floor(.5+scale*((v+1)/2))
        expected = [[[quant(v) for v in row] for row in site] for site in direct]
        np.testing.assert_array_equal(codes,expected)
        counts = [len(set(map(tuple,site))) for site in expected]
        print('counts',mode,seed,bits,'signed' if signed else 'offset',counts.count(1),min(counts),max(counts))
        if bits==8 and not signed:
            np.testing.assert_array_equal(codes,labels(mode,seed)[:,:,:3])
            for i,n in enumerate(counts):
                if n!=1:
                    continue
                u = normals[i]
                angles = np.arctan2(np.linalg.norm(np.cross(u[0],u),axis=1),u@u[0])
                chord = [2*asin(dist(row,direct[i][0])/2) for row in direct[i]]
                np.testing.assert_allclose(angles,chord,rtol=0,atol=1e-12)
                print('site',mode,seed,i,*expected[i][0],f'{degrees(max(angles)):.12e}')


if __name__=='__main__':
    for mode,seed in product(('neural','reference'),(142,251)):
        check(mode,seed)
