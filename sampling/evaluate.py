"""Error-independent light choice on the same synthetic forecasts and materials."""
from pathlib import Path
import math
import sys
import numpy as np
from law import EPS, reduce_nights, statistics, family_counts, log_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'sensitivity'))
import transfer as tr


def cells():
    scope = {tuple(f[:4]): [float(f[j]) for j in (4,5,6,8,9)]
             for f in map(str.split, (HERE.parent/'display'/'sharing.txt').read_text().splitlines()[1:])}
    assert len(scope) == 24
    states = tr.base.inputs()
    table = tr.base.trial.fit(*tr.base.trial.training())
    for step in (2,10):
        y = states[step]
        target = tr.checked_contrast(tr.shade(tr.study.material(y,'reference'))[0])
        loss = {}
        for arm, z in dict(tr.forecast(step,y),Replay=y).items():
            surfaces = dict(analytic=tr.study.material(z,'reference'),
                            neural=tr.study.material(z,'neural'),
                            table=tr.base.trial.table_surface(z,tr.study.IDS,table))
            for name, surface in surfaces.items():
                error = tr.checked_contrast(tr.shade(surface)[0]) - target
                assert error.shape == (512,64,12)
                loss[arm,name] = abs(error).mean(axis=1)
        for group, select in tr.GROUPS.items():
            for family, fixed in [('forecast', tr.MODES), ('material', tr.ARMS)]:
                for f in fixed:
                    key = (str(step),group,family,f)
                    a, b = ((('Combined',f),('WeatherFlag',f)) if family=='forecast'
                            else ((f,'table'),(f,'neural')))
                    d = (loss[a]-loss[b])[:,select]
                    tr.check([d.mean(),d.mean(axis=0).min(),d.mean(axis=0).max(),
                              d.min(axis=1).mean(),d.max(axis=1).mean()], scope.pop(key))
                    yield key, d
    assert not scope


def number(x):
    return '-' if x is None else f'{x:.15g}'


def run():
    results = list(cells())
    print('step group family fixed draws gap sd log10_bound t fail reverse tie total')
    for n in (1,4,512):
        for family in ('forecast','material'):
            bounds = []
            masks = {g: [] for g in tr.GROUPS}
            tied = 0
            for key,d in results:
                if key[2] != family:
                    continue
                gap, sd, stats = statistics(reduce_nights(d,n))
                tr.check(gap, d.mean())
                assert (stats is None) == (abs(d.mean()) <= EPS)
                prefix = (*key,n,number(gap),number(sd))
                if stats is None:
                    print(*prefix,'raw_tie - - - - -')
                    tied += 1
                    continue
                p, t, mask, rev = stats
                bounds.append(p)
                suffix = ['-']*4
                if mask is not None:
                    masks[key[1]].append(mask)
                    count = int(mask.sum())
                    suffix = [count,rev,count-rev,len(mask)]
                print(*prefix,number(p),number(t),*suffix)
            assert len(bounds)+tied == 12
            if tied:
                print('family',family,n,'raw_ties',tied,'unranked')
                continue
            cap = log_union(bounds)
            exact = ['-','-']
            if n != 512:
                assert all(len(items)==6 for items in masks.values())
                exact = family_counts(masks.values())
                if exact[0]:
                    assert math.log10(exact[0]/exact[1]) <= cap+1e-8
            print('family',family,n,'log10_upper',number(cap),
                  'below_0.05',int(cap < math.log10(.05)),'fail_total',*exact)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
