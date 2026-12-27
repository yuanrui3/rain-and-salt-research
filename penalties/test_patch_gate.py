"""Check continuous coefficients and rounded extrema from scalar waves."""
from pathlib import Path
from test_patch_normal import scalar,smooth
from patch_gate import np,N,P,MODES,PHASES,load_model,direct,coefficients


def check():
    model = load_model()
    rows = iter(Path(__file__).with_name('patch-gate.txt').read_text().splitlines())
    for mode in MODES:
        for phase in PHASES:
            raw = scalar(model,mode,phase)
            s = .14*raw[:,:,:2]
            r = .42*np.arange(N)[:,None]/255+.16*raw[:,:,2]
            for a,b in zip((s,r),coefficients(model,mode,phase)):
                np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)
            ds = np.hypot(*np.diff(s,axis=0).transpose(2,0,1)).max()
            dr = np.abs(r[1:]-r[:-1]).max()
            expect = [255*dr,127.5*ds,360/np.pi*np.arctan2(ds,np.sqrt(4-ds*ds))]
            peak = np.zeros(2)
            for k,g in enumerate([0.,.37,1.]+[smooth(i/255/.9-.04/.9) for i in range(256)]):
                x,y = (g*s).transpose(2,0,1)
                v = np.stack((x,y,np.ones((N,P))),axis=-1)/np.sqrt(1+x*x+y*y)[:,:,None]
                a = .09+g*r
                if k<3:
                    np.testing.assert_allclose(np.dstack((v,a)),direct(model,mode,phase,g),atol=1e-12,rtol=0)
                else:
                    for j,z in enumerate((np.trunc(255*a+.5),np.trunc(128+127.5*v))):
                        peak[j] = max(peak[j],abs(z[1:]-z[:-1]).max())
            row = next(rows).split()
            assert row[:2]==[mode,str(phase)]
            np.testing.assert_allclose(list(map(float,row[2:])),[*expect,int(max(expect[:2])<1-1e-9),*peak],
                                       atol=1e-9,rtol=0)
    assert not list(rows)


if __name__=='__main__':
    check()
