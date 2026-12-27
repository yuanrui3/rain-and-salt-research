"""Within-pair lookup bounds and physical restarts after an appearance match."""
import numpy as np
from patch_return import fixture,study,load_model,MODES,states,pixels,describe
from patch_collision import readings


def features(z):
    cover,_,frost = study.SURFACE.packed(z).T
    h,r = z.T
    return dict(cover=cover,frost=frost,ice=h<0,heat=h,rime=r,both=cover.astype(int)*256+frost)


def alternatives(z):
    h,r = z.T
    u = np.clip(-h/1.6,0,1)
    den = 255*.85*u*u*(3-2*u)
    inv = np.divide(features(z)['frost'],den,out=np.zeros_like(r),where=den>0)
    avg = np.repeat(r.reshape(-1,2).mean(axis=1),2)
    return dict(identity=z.copy(),copy=np.repeat(z[::2],2,axis=0),
                zero=np.column_stack((h,r*0)),mean=np.column_stack((h,np.where(h<0,avg,0))),
                inverse=np.column_stack((h,np.clip(inv,0,1))))


def probes(z,mode,model):
    x = features(z)
    u = np.clip((x['cover']/255-.04)/.9,0,1)
    a = readings(x['frost'].astype(int),u*u*(3-2*u),mode,model)
    return np.floor(a*255+.5).astype(int)


def main():
    model = load_model()
    z,_,events = fixture(model)
    paths = {key:states(start,events['cold'],0) for key,start in alternatives(z).items()}
    for mode in MODES:
        base = pixels(paths['identity'],mode,model)
        initial = probes(z,mode,model)
        gap,_,_,first = describe(base)
        for key,a in features(z).items():
            tied = a[::2]==a[1::2]
            peak = int(gap[:,tied].max(initial=0))
            print(mode,'lookup',key,tied.sum(),peak,(peak+1)//2)
        for key,start in alternatives(z).items():
            y = pixels(paths[key],mode,model)
            changed = (probes(start,mode,model)!=initial).any(axis=(2,3)).sum()
            _,_,ever,onset = describe(y)
            err = y-base
            peaks = np.abs(err).max(axis=(0,2,3))
            contrast = np.abs(err[:,:,0]-err[:,:,1]).max()
            print(mode,'restart',key,changed,ever.sum(),(first!=onset).sum(),peaks.max(),
                  f'{peaks.mean():.9f}',(peaks==0).sum(),contrast,flush=True)


if __name__=='__main__':
    main()
