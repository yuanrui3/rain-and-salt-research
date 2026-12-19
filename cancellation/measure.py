"""Training-only decomposition of forecast and material interaction errors."""
from pathlib import Path
import sys
import numpy as np
import check

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'chronology'))
from predict import forecast, study, audit

base = study.base
trial = base.trial
EPS = 1e-12
CHANNELS = {'roughness':slice(3,4), 'normal':slice(0,3)}


def close(x, y):
    np.testing.assert_allclose(x, y, atol=EPS, rtol=0)


def mean(field):
    return field.mean(axis=1).mean()


def sign(x):
    return int(x > EPS)-int(x < -EPS)


def square(x):
    return np.sum(x*x, axis=-1)


def scores(s, r, t):
    assert s.shape == r.shape == t.shape and s.ndim == 3
    assert all(np.isfinite(a).all() for a in (s,r,t))
    close(s+r, t)
    a, b, c = [square(v) for v in (s,r,t)]
    cross = 2*np.sum(s*r, axis=-1)
    close(c, a+b+cross)
    close(cross, (square(s+r)-square(s-r))/2)
    lengths = [mean(np.sqrt(v)) for v in (a,b,c)]
    ss, rr, tt, term = [mean(v) for v in (a,b,c,cross)]
    delta = tt-ss
    close(tt, ss+rr+term)
    close(term, mean((square(s+r)-square(s-r))/2))
    nights = (c-a).mean(axis=1)
    close(nights.mean(), delta)
    counts = [int(np.count_nonzero(z)) for z in (nights < -EPS, abs(nights) <= EPS, nights > EPS)]
    assert sum(counts) == len(nights)
    return [*lengths,ss,rr,tt,term,delta], [sign(term)<0,sign(delta)<0], counts


def controls():
    s = np.array([[[1.,0.,0.]]])
    for x, y, negative, reduced, change in [
            (-1,0,True,True,-1), (0,1,False,False,1), (1,0,False,False,3),
            (-3,0,True,False,3), (0,0,False,False,0), (-2,0,True,False,0)]:
        r = np.array([[[x,y,0.]]])
        values, flags, counts = scores(s, r, s+r)
        assert flags == [negative,reduced] and values[-1] == change
        assert counts[sign(change)+1] == 1
    assert [sign(v) for v in (-EPS,0,EPS)] == [0,0,0]
    s = np.array([[[1.],[1.]], [[0.],[2.]], [[1.],[1.]]])
    r = np.array([[[-1.],[-1.]], [[2.],[-2.]], [[1.],[-1.]]])
    assert scores(s, r, s+r)[2] == [1,1,1]


def analytic(z):
    values = study.material(z, 'reference')
    base.audit(z, values)
    alternate = audit.render(z.reshape(-1,2), 'reference').reshape(values.shape)
    close(values, alternate)
    return base.interaction(values)


def compare(step, arm, p, target, table, model, previous):
    ref = analytic(p)
    outputs = {'table':trial.table_surface(p, study.IDS, table),
               'neural':study.material(p,'neural')}
    check.verify(p, outputs, model, table)
    fits = {m:base.interaction(v) for m,v in outputs.items()}
    expected = previous[str(step),arm]
    for k,(channel,idx) in enumerate(CHANNELS.items()):
        results = {}
        for name, out in fits.items():
            s, r, t = (diff[...,idx] for diff in (ref-target, out-ref, out-target))
            values, flags, counts = scores(s,r,t)
            if name == 'neural':
                assert abs(values[2]-expected[k]) < 1e-9
            print('cell',step,arm,channel,name,*(f'{x:.14f}' for x in values),*flags,*counts)
            results[name] = values
        # Compare squared residuals and squared totals with the same dead band.
        winners = []
        for column in (4,5):
            gap = results['table'][column]-results['neural'][column]
            winners.append(('table','tie','neural')[sign(gap)+1])
        print('rank',step,arm,channel,*winners,winners[0]!=winners[1])


def run():
    controls()
    base.controls()
    states = base.inputs()
    table = trial.fit(*trial.training())
    model = trial.load_model()
    earlier = (HERE.parent/'chronology'/'results.txt').read_text().splitlines()
    previous = {}
    for line in earlier:
        fields = line.split()
        if fields[0] == 'overall' and fields[1] in ('2','10'):
            previous[fields[1],fields[2]] = [float(v) for v in fields[6:8]]
    print('cell step predictor channel material meanS meanR meanT S2 R2 T2 cross delta negative reduced lower tied higher')
    print('rank step predictor channel lower_R2 lower_T2 changed')
    for step in (2,10):
        y = states[step]
        target = analytic(y)
        predictions = forecast(step,y)
        for arm in ('WeatherFlag','Combined'):
            compare(step, arm, predictions[arm], target, table, model, previous)
    print('PASS closure, polarization, controls, prior distances and alternate material checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
