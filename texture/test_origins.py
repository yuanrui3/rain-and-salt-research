"""Asymmetric toy fields identify transposes and incorrect block origins."""
import numpy as np
from origins import OFFSETS,methods,grid
from storage import reconstruct,pack
from registered import PIXELS


def run():
    assert len(PIXELS)==len(set(PIXELS))==64
    for u,v in OFFSETS:
        cells = set()
        for x,y in PIXELS:
            assert x%4==y%4==0
            assert (x//4,y//4)==((x+u)//4,(y+v)//4)
            for dx,dy in OFFSETS:
                i,j = x-u+dx,y-v+dy
                assert 0<=i<128 and 0<=j<128
                cells.add((i,j))
        assert len(cells)==1024
    y,x = np.mgrid[:128,:128]/128
    toy = np.stack([x,y/2,.125+0*x],axis=-1)
    blocks = grid(toy)
    expected = np.stack([np.array([toy[j+v,i+u] for i,j in PIXELS]) for u,v in OFFSETS])
    assert np.count_nonzero(blocks[0]!=blocks[0,0])>0
    np.testing.assert_array_equal(blocks[...,2],.125)
    keys = np.array([np.stack([x*t/6,y*t*t/7,.09+.5*t**3*(1-x*y)],axis=-1)
                     for t in np.arange(16)/15])
    out = methods(keys)
    for name,arr in out.items():
        assert arr.shape==(2,16,16,64,3)
        ref = keys
        if name!='uncompressed':
            data = pack(keys,name)
            assert len(data)==(393600 if name=='full' else 73896)
            ref = reconstruct(data,name,128,128)[::2]
        for n,(u,v) in enumerate(OFFSETS):
            exact = ref[:,8+v::16,8+u::16].reshape(16,64,3)
            np.testing.assert_allclose(arr[1,n],exact,atol=1e-12,rtol=0)
    np.testing.assert_allclose(out['uncompressed'][1,:,15,:,:2],expected[...,:2]*[1/6,2/7])
    np.testing.assert_array_equal(out['uncompressed'][0],np.broadcast_to(out['uncompressed'][1,0],
                                                                     (16,16,64,3)))
    print('PASS 16 origins, 64 disjoint blocks, direct and basis bytes, both site layouts')


if __name__=='__main__':
    run()
