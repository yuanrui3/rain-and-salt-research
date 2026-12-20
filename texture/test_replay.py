"""Synthetic controls for both readers and loss reports without any replay inputs."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from replay import (target,second_target,close,paired,report,LABELS,CHANNELS,PHASES,
                    contrast,ROOT,branch)


def run():
    assert (ROOT/'interaction/contrast.py').resolve()==ROOT.joinpath(contrast.__file__).resolve()
    f = np.array([[[.2,.2],[.8,.5]],[[.1,.33],[.4,1.]],[[0,0],[0,0]]])
    y,y2 = target(f,37),second_target(f,37)
    close(y,y2)
    for sl in CHANNELS.values():
        a,b = y[...,sl],y2[...,sl]
        close(paired(a,a,b,b),np.zeros((2,3)))
        # Reorder both histories consistently. Signed effects change sign but losses do not.
        ids = np.arange(12).reshape(3,2,2)[:,::-1].ravel()
        e = np.arange(a.size).reshape(a.shape)*1e-5
        close(paired(a+e,a,b+e,b),paired((a+e)[ids],a[ids],(b+e)[ids],b[ids]))
        assert branch(a).shape==(3,64,4,a.shape[-1])
        with np.testing.assert_raises(AssertionError):
            paired(a,a,b[ids],b)
    fake,repairs = {},{}
    for step in (2,10):
        for phase in PHASES:
            for name in LABELS:
                repairs[step,phase,name] = (0,0)
                for kind in CHANNELS:
                    key = step,kind,phase,name
                    fake[key] = np.array([.25,1.,0.])
                    if name=='offset' and kind=='normal':
                        fake[key] = np.array([1.,0.,-4.])
    out = StringIO()
    with redirect_stdout(out):
        report(fake,fake,repairs)
    lines = out.getvalue().splitlines()
    assert len(lines)==354
    from check_replay import check
    summary,repairs = check(lines)
    assert repairs==[0,0] and [r[7] for r in summary]==[8,0,8,0]
    for step in (2,10):
        assert f'counts {step} normal 8 8 8 reversal' in lines
        assert f'counts {step} roughness 0 0 0 no_reversal' in lines
    print('PASS reference alignment, history swaps, altered responses and four toy decisions')


if __name__=='__main__':
    run()
