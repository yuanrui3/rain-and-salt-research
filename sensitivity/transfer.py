"""Fixed probe lighting applied after each endpoint prediction."""
import sys
import numpy as np
from design import HERE, inputs

sys.path.insert(0, str(HERE.parent/'chronology'))
from predict import forecast, study

base = study.base
contrast = base.interaction
ARMS = ('Replay','WeatherFlag','Combined')
MODES = ('analytic','table','neural')
GROUPS = {'plane':slice(0,8),'outside':slice(8,12)}
EPS = 1e-10


def check(actual,expected):
    np.testing.assert_allclose(actual,expected,atol=EPS,rtol=0)


def shade(material):
    lights,views = np.array(inputs('Full')[0]).transpose(1,0,2)
    halves = lights+views
    halves /= np.linalg.norm(halves,axis=1,keepdims=True)
    n,r = material[...,:3],material[...,3:]
    assert np.all((r>0)&(r<1))
    check(np.linalg.norm(n,axis=-1),1.)
    l,h = n @ lights.T, n @ halves.T
    image = np.maximum(0,l)*(.3+.5*np.maximum(0,h)**(2/r**2-2))
    # Independent angles, direct components and exp/log on both end probes.
    angles = [(t,0) for t in (-65,-43,-27,-8,15,25,37,50)]
    angles += [(18,90),(38,-90),(65,47),(43,160)]
    t,a = np.radians(angles).T
    x,y,z,w = np.moveaxis(material[:,:,:,::63,:],-1,0)[...,None]
    side = x*np.cos(a)+y*np.sin(a)
    incident = z*np.cos(t)+side*np.sin(t)
    half = z*np.cos(t/2)+side*np.sin(t/2)
    power = 2*(1-w*w)/(w*w)
    lobe = np.where(half>0,np.exp(power*np.log(np.maximum(1e-300,half))),0.)
    check(image[:,:,:,::63,:],np.maximum(0,incident)*(.3+.5*lobe))
    return image,l<0,h<0


def checked_contrast(arr):
    value = contrast(arr)
    check(value,np.einsum('ij,nij...->n...',np.array([[-1,1],[1,-1]]),arr))
    check(contrast(np.broadcast_to(arr[:,:1],arr.shape)),0.)
    return value


def mae(x):
    return abs(x).reshape(512,-1).mean(1).mean()


def run():
    earlier = (HERE.parent/'chronology'/'results.txt').read_text().splitlines()
    prior = {tuple(f[1:3]):list(map(float,f[5:8])) for f in map(str.split,earlier)
             if f[0]=='overall' and f[1] in ('2','10')}
    states = base.inputs()
    table = base.trial.fit(*base.trial.training())
    metrics = {}
    print('cell step group arm material endpoint interaction clipped_light clipped_half')
    for step in (2,10):
        y = states[step]
        estimates = dict(forecast(step,y),Replay=y)
        ref = study.material(y,'reference')
        target = shade(ref)[0]
        true = checked_contrast(target)
        for name,subset in GROUPS.items():
            print('zero',step,name,f'{mae(true[...,subset]):.10f}')
        for arm in ARMS:
            p = estimates[arm]
            outputs = {'analytic':study.material(p,'reference'),
                       'table':base.trial.table_surface(p,study.IDS,table),
                       'neural':study.material(p,'neural')}
            if arm!='Replay':
                scalar = mae(checked_contrast(p)-checked_contrast(y))
                vector = base.error(contrast(outputs['neural'])-contrast(ref)).mean(0)
                check([scalar,*vector],prior[str(step),arm])
            for mode in MODES:
                image,l,h = shade(outputs[mode])
                delta = checked_contrast(image)-true
                for name,subset in GROUPS.items():
                    pair = np.array([mae((image-target)[...,subset]),mae(delta[...,subset])])
                    if arm=='Replay' and mode=='analytic':
                        assert not np.any(pair)
                    metrics[step,name,arm,mode] = pair
                    print('cell',step,name,arm,mode,*(f'{x:.10f}' for x in pair),
                          l[...,subset].sum(),h[...,subset].sum())
    assert len(metrics)==36
    for group in GROUPS:
        for mode in MODES:
            differences = [metrics[k,group,'Combined',mode]-metrics[k,group,'WeatherFlag',mode]
                           for k in (2,10)]
            print('gain',group,mode,bool(np.all(np.array(differences)<-EPS)))
        for step in (2,10):
            for arm in ARMS:
                table_value = metrics[step,group,arm,'table'][1]
                gap = table_value-metrics[step,group,arm,'neural'][1]
                winner = 'tie' if abs(gap)<=EPS else 'table' if gap<0 else 'neural'
                if arm=='Replay':
                    baseline = winner
                print('lower',step,group,arm,winner,'changed',winner!=baseline)
    print('PASS half angles, signed contrasts, identical orders, previous scores and zero control')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
