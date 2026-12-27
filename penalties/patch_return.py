"""Return of a material distinction during the same subsequent weather."""
import numpy as np
from patch_collision import source,study,load_model,MODES,readings,tied
from patch_storm import table

POND = study.obs.pond


def fixture(model):
    ref,g,c = source()
    _,e = POND.generate('train')
    thaw = e[np.isin(e[:,3,2],[1440,1920,2400,2880,3360]),4]
    assert (thaw[:,2]==11040).all()
    keep = c[::2]!=c[1::2]
    for mode in MODES:
        matched = tied(readings(c,g,mode,model),8)
        assert (keep&matched).sum()==13
        keep &= matched
    rows = np.repeat(keep,2)
    events = thaw[rows]
    np.testing.assert_array_equal(events[::2],events[1::2])
    cold = events.copy()
    cold[:,3:] = [-6,2,-.5,.5,4,0,85,0]
    return ref[rows],(g[rows].reshape(-1,2)==0).sum(axis=1),{'thaw':events,'cold':cold}


def states(z,event,step):
    e = event.copy()
    if not step:
        timed = np.tile(e,(184,1))
        timed[:,2] = np.repeat(60*np.arange(1,185),len(z))
        return POND.advance(np.tile(z,(184,1)),timed,0).reshape(184,len(z),2)
    e[:,2] = 60
    out = []
    for _ in range(184):
        z = POND.advance(z,e,step)
        out.append(z)
    return np.stack(out)


def pixels(path,mode,model):
    packed = study.SURFACE.packed(path.reshape(-1,2))
    u = np.clip((packed[:,0]/255-.04)/.90,0.,1.)
    gate = u*u*(3-2*u)
    f = packed[:,2]/255
    rough = study.SURFACE.material(f,gate,mode)[...,3]
    return np.floor(255*rough+.5).astype(int).reshape(184,-1,2,16)


def describe(values):
    gap = np.abs(values[:,:,0]-values[:,:,1]).max(axis=-1)
    diff = gap>0
    ever = diff.any(axis=0)
    return gap,diff,ever,np.where(ever,diff.argmax(axis=0)+1,0)


def main():
    model = load_model()
    z,zero,events = fixture(model)
    for name,event in events.items():
        control = states(np.repeat(z[::2],2,axis=0),event,0)
        np.testing.assert_array_equal(control[:,::2],control[:,1::2])
        path = states(z,event,0)
        replay = states(z,event,10)
        masks = []
        for mode in MODES:
            assert not describe(pixels(control,mode,model))[2].any()
            gap,diff,ever,first = describe(pixels(path,mode,model))
            masks.append(ever)
            times = first[ever]
            dates = (times.min(),np.median(times),times.max()) if len(times) else ('-',)*3
            again = (diff[:-1]&~diff[1:]).any(axis=0)
            print(name,mode,ever.sum(),*dates,diff[-1].sum(),again.sum(),gap.max(),
                  *np.bincount(zero[ever],minlength=3))
            _,_,ten,start = describe(pixels(replay,mode,model))
            print('step10',ten.sum(),(ever!=ten).sum(),(first!=start).sum())
        print('both',(masks[0]&masks[1]).sum(),flush=True)


if __name__=='__main__':
    main()
