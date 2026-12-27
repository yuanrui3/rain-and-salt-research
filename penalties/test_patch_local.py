"""Explicit bin membership and scalar trajectory verification."""
import numpy as np
from patch_local import MAX,bounds,encode,decode,fixture,load_model,branch
from test_patch_return import path,smooth
from test_patch_memory import codes


def test_branch(state,event):
    h,r = state
    c,f,d = codes(state)
    grid = np.arange(MAX+1) if h<0 else np.array([0])
    admitted = grid[np.trunc(.5+grid/MAX*d)==f]
    a,b = int(admitted[0]),int(admitted[-1])
    assert bounds(h,f)==(a,b)
    lo = list(path((h,0.),event,False))
    hi = list(path((h,float(h<0)),event,False))
    def response(vals):
        out = np.empty((len(vals),len(lo)),np.uint8)
        for j,((heat,u),(heat2,v)) in enumerate(zip(lo,hi)):
            assert heat==heat2
            out[:,j] = np.trunc(.5+216.75*smooth(-heat/1.6)*(u+(v-u)*vals))
        return out
    all_codes = response(grid/MAX)
    baseline = response(np.array([r]))[0].astype(int)
    width,summary = branch(state,event)
    assert width==(len(set(map(bytes,all_codes[admitted])))-1).bit_length()
    for scheme,available in enumerate((admitted,grid)):
        for bits in range(17):
            keys = np.arange(len(available))*(1<<bits)//len(available)
            np.testing.assert_array_equal(encode(available/MAX,bits,int(available[0]),int(available[-1])),keys)
            labels,start,sizes = np.unique(keys,return_index=True,return_counts=True)
            mid = available[start+(sizes-1)//2]
            np.testing.assert_array_equal(decode(labels,bits,int(available[0]),int(available[-1])),mid)
            missing = np.setdiff1d(np.arange(1<<bits),labels)
            if len(missing):
                try:
                    decode(missing[:1],bits,int(available[0]),int(available[-1]))
                except ValueError:
                    pass
                else:
                    raise AssertionError('unused code')
            assigned = np.repeat(mid,sizes)
            test = assigned[admitted-available[0]]
            delta = abs(all_codes[admitted].astype(np.int16)-all_codes[test]).max()
            j = int(np.argmin(abs(available[::-1]/MAX-r)))
            value = assigned[-1-j]
            expected = [int((test<a).any() or (test>b).any()),delta,int(value<a or value>b),abs(baseline-all_codes[value]).max()]
            np.testing.assert_array_equal(expected,summary[scheme,bits])


if __name__=='__main__':
    assert encode(.5,16,0,MAX)==32768
    z,_,events = fixture(load_model())
    for q,e in zip(z,events['cold']):
        test_branch(q,e)
