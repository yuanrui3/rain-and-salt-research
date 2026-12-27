"""Verify nested equalities and all sixteen reported rows."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import rounding_codes as c


def controls():
    codes = np.zeros((4,4,2),dtype=int)
    codes[:,2:,0] = 255
    codes[0,:2,0] = 254
    assert np.all(c.m.mask(codes[0,:,0].astype(np.uint8))==1)
    field = np.array([[1.,1.,1.,1.],[1.,2.,2.,3.],[0.,0.,1.e-10,0.],
                      [1.,2.**-60,1.,0.]])[:,:,None,None]
    _,_,flags,changed = c.chain(codes,field)
    assert flags.astype(int).tolist()==[[0,1,1,1],[0,0,1,1],[0,0,0,1],[0,0,0,1]]
    assert changed.tolist()==[False,False,False,True]


def verify():
    controls()
    out = StringIO()
    with redirect_stdout(out):
        c.report()
    paper = Path(__file__).with_name('RoundingCodes.md').read_text().splitlines()
    seen = set()
    for line in out.getvalue().splitlines():
        arm,mode,source,channel,*vals = line.split()
        key = arm,mode,source,channel
        assert key not in seen and (mode,source) in c.s.ident.CONFIGS
        assert channel in ('rough','normal')
        seen.add(key)
        name = {'main':'Lower','both':'Higher'}[arm]
        assert vals[:5]==('0 0 0 1 1' if arm=='main' else '0 1 1 0 0').split()
        assert vals[-1]=='0'
        assert paper.count('| '+' | '.join([name,source.title(),*vals[5:-1]])+' |')==1
    assert len(seen)==16
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
