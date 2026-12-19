"""Test chronology, arrival and common weather independently on training folds."""
import numpy as np
from predict import forecast, audit, study, HERE

interaction = study.base.interaction
METRICS = ('endpoint','action','interaction','roughness','normal')
PAIRS = [('Combined','WeatherFlag'), ('WeatherFlag','Flag'),
         ('Combined','WeatherFrost'), ('Swapped','Combined')]


def fmt(arr):
    return ' '.join(f'{x:.10f}' for x in arr)


def alternate(pred):
    signal = audit.render(pred.reshape(-1,2),'neural')
    change = (signal[:,1]-signal[:,0]).reshape(512,2,64,4)
    return change[:,0]-change[:,1]


def measure(y, target, pred):
    raw = pred-y
    endpoint = abs(raw).mean(axis=(1,2))
    response = abs(study.response(raw)).mean(axis=1)
    effect = interaction(pred)
    scalar = abs(effect-interaction(y))
    material = interaction(study.material(pred,'neural'))
    np.testing.assert_allclose(material,alternate(pred),rtol=0,atol=1e-12)
    scores = np.column_stack((endpoint,response,scalar,study.base.error(material-target)))
    return scores,effect


def row(text, prefix):
    entries = [line.split() for line in text if line.startswith(prefix+' ')]
    assert len(entries) == 1
    return entries[0]


def run():
    study.base.controls()
    states = study.base.inputs()
    reference = interaction(states[2])
    tol = np.maximum(1e-12, abs(reference-interaction(states[10])))
    groups = {'positive':reference>tol, 'negative':reference < -tol, 'unresolved':abs(reference)<=tol}
    assert [use.sum() for use in groups.values()] == [486,22,4]
    old = HERE.parent/'forecast'
    earlier = (old/'results.txt').read_text().splitlines()
    signs = (old/'signs.txt').read_text().splitlines()
    decisions = {pair:True for pair in PAIRS}
    print('overall step arm', *METRICS, 'balanced')
    print('class step arm group predicted_positive negative zero', *METRICS)
    for step in (2,10):
        y = states[step]
        future = study.material(y,'reference')
        study.base.audit(y,future)
        target = interaction(future)
        results = {}
        for mode,pred in forecast(step,y).items():
            scores,effect = measure(y,target,pred)
            direction = np.where(abs(effect)<=1e-12,0,np.sign(effect))
            balanced = (np.mean(direction[groups['positive']]==1)
                        +np.mean(direction[groups['negative']]==-1))/2
            avg = scores.mean(axis=0)
            results[mode] = avg
            print('overall',step,mode,fmt(avg),f'{balanced:.10f}')
            if mode == 'Combined':
                check = row(earlier,f'{step} ordered5')
                np.testing.assert_allclose(avg[:3],list(map(float,check[3:6])),rtol=0,atol=1e-9)
                prev = row(signs,f'balanced {step} ordered5')
                assert abs(float(prev[3])-balanced)<1e-9
            weighted = np.zeros(5)
            for group,use in groups.items():
                counts = [int(np.count_nonzero(direction[use]==i)) for i in (1,-1,0)]
                assert sum(counts)==use.sum()
                mean = scores[use].mean(axis=0)
                weighted += mean*use.mean()
                if mode == 'Combined':
                    check = row(signs,f'{step} ordered5 {group}')
                    assert list(map(int,check[3:6])) == counts
                    np.testing.assert_allclose(mean[2:],list(map(float,check[6:])),atol=1e-9,rtol=0)
                print('class',step,mode,group,*counts,fmt(mean))
            np.testing.assert_allclose(weighted, avg, atol=1e-12, rtol=0)
        for a,b in PAIRS:
            diff = results[a]-results[b]
            failed = [m for k,(m,d) in enumerate(zip(METRICS,diff,strict=True))
                      if (d > 1e-10 if k < 2 else d >= -1e-10)]
            decisions[a,b] &= not failed
            print('difference',step,a,b,fmt(diff),'failed',*(failed or ['none']))
    for (a,b),gain in decisions.items():
        print('joint',a,b,gain)
    print('PASS paired designs, closed form, centered SVD, group totals and prior scores')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
