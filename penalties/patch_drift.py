"""Matched-schedule specular contrast on the original ice predictors."""
from importlib.util import spec_from_file_location,module_from_spec
from patch_light import np,signal
from patch_storm import study
from patch_slope import rounded

ARMS = ('both','main','coarse')


def read():
    spec = spec_from_file_location('schedule_inputs',study.ROOT/'schedule-pairs'/'inputs.py')
    loader = module_from_spec(spec)
    spec.loader.exec_module(loader)
    return loader.load()


def light(fields,key):
    n = fields['normal_order'].reshape(-1,3)
    r = fields['rough_order'].ravel()
    if key!='float':
        v = n[:,:2]/n[:,2:]
        assert abs(v).max()<=.21
        u = np.floor(v*127/.21+.5)*.21/127 if key=='signed' else .21*(2*rounded((v/.21+1)/2,8)-1)
        n = np.column_stack((u,np.ones(len(u))))
        n /= np.linalg.norm(n,axis=1,keepdims=True)
        r = rounded(r,8)
    return signal(n,r).reshape(164,-1,2,16,33)


def summary(y,t):
    effect = y[:,:,0]-y[:,:,1]
    truth = t[:,:,0]-t[:,:,1]
    drift = effect[:,1]-effect[:,0]
    rms = lambda x: np.mean(x*x)**.5
    return [rms(drift),rms(effect-truth),rms(y-t)],np.mean(drift**2,axis=(1,2))


def report(predictions,ref):
    truth = light(ref,'float')
    for key in ('float','signed','unsigned'):
        paths = {k:light(predictions[k],key) for k in ARMS}
        for start in (0,1):
            mse = []
            for k,y in paths.items():
                scores,per = summary(y[...,start:],truth[...,start:])
                yield key,start,k,*(f'{x:.10f}' for x in scores)
                mse.append(per)
            a,b = mse[:2]
            gap = np.sqrt(a)-np.sqrt(b)
            yield key,start,'paired',(gap< -1e-10).sum(),(abs(gap)<=1e-10).sum(),(gap>1e-10).sum()
            if key=='float' and not start:
                def omit(x):
                    return np.sqrt(np.maximum(0,x.sum()-x)/163)
                d = omit(a)-omit(b)
                yield key,start,'omit',f'{d.min():.10f}',f'{d.max():.10f}'


if __name__=='__main__':
    for row in report(*read()):
        print(*row)
