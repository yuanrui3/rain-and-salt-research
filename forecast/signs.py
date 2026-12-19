"""Post hoc direction check. No change to the forecast or the original decision."""
from pathlib import Path
import numpy as np
import study as s
import audit


def run():
    states = s.base.inputs()
    target = s.base.interaction(states[2])
    tol = np.maximum(1e-12, abs(target-s.base.interaction(states[10])))
    groups = {'positive':target>tol, 'negative':target < -tol, 'unresolved':abs(target)<=tol}
    assert [m.sum() for m in groups.values()] == [486,22,4]
    report = Path(__file__).with_name('results.txt').read_text().splitlines()
    print('step method class positive negative zero interaction_MAE roughness normal')
    for step, name in [(2, 'finer.jsonl'), (10, 'pairs.jsonl')]:
        y = states[step]
        ref = s.base.interaction(s.material(y, 'reference'))
        w, z = s.inputs(step)
        data = audit.read(s.ROOT/name)
        for mode in ('uniform', 'adaptive', 'ordered', 'full'):
            key = mode if mode == 'full' else mode+'5'
            pred, _ = s.forecast(w,z,y,mode,5)
            other, _ = audit.estimate(key,*data)
            np.testing.assert_allclose(other, pred.reshape(-1,2), atol=1e-8, rtol=0)
            effect = s.base.interaction(pred)
            sign = np.where(abs(effect)<=1e-12, 0, np.sign(effect))
            err = abs(effect-s.base.interaction(y))
            surface = s.base.error(s.base.interaction(s.material(pred, 'neural'))-ref)
            weighted = 0.
            for group, use in groups.items():
                counts = [int(sum(sign[use] == v)) for v in (1,-1,0)]
                assert sum(counts) == use.sum()
                means = [err[use].mean(), *surface[use].mean(axis=0)]
                weighted += means[0]*use.mean()
                print(step, key, group, *counts, *(f'{x:.9f}' for x in means))
            baseline = next(row for row in report if row.startswith(f'{step} {key} '))
            assert abs(weighted-float(baseline.split()[5])) < 1e-9
            pos = np.mean(sign[groups['positive']] == 1)
            neg = np.mean(sign[groups['negative']] == -1)
            score = (pos+neg)/2
            print('balanced', step, key, f'{score:.9f}', 'above_half', score > .5)


if __name__ == '__main__':
    run()
