"""Separate angular replay, fold reconstruction, exact unions and scalar log check."""
from itertools import product
import math
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'display'))
from audit_balanced import field, study, forecast, trial

EPS = 1e-10


def near(a, b):
    assert math.isclose(a, float(b), abs_tol=EPS, rel_tol=0), (a,b)


def log_check(a, b):
    assert math.isclose(a, float(b), abs_tol=1e-8, rel_tol=1e-12), (a,b)


def scalar_limit(x, t):
    scale = max(abs(v) for row in x for v in row)
    def one(row):
        terms = [t*((EPS-v)/scale) for v in row]
        m = max(terms)
        return m + math.log(math.fsum(math.exp(v-m) for v in terms)/len(row))
    return math.fsum(map(one, x))/math.log(10)


def check(blocks, columns):
    n, gap, sd, bound, tilt, *counts = columns
    n = int(n)
    assert n == len(blocks) and len(counts) == 4
    width = len(blocks[0])
    mu = math.fsum(v for row in blocks for v in row)/(n*width)
    near(mu, gap)
    assert abs(mu) > EPS  # All archived full-light comparisons are ranked.
    var = math.fsum((u-v)**2 for row in blocks for u,v in product(row, repeat=2))
    var /= 2*(n*width)**2
    near(math.sqrt(var), sd)
    x = [[math.copysign(1.,mu)*v for v in row] for row in blocks]
    if math.fsum(map(min,x))/n > EPS:
        assert (bound, tilt) == ('-inf','-')
        limit = -math.inf
    else:
        t = float(tilt)
        assert t == 0 or any(math.isclose(t, 2**(k*.25),rel_tol=1e-13)
                             for k in range(-80,65))
        limit = scalar_limit(x,t)
        assert math.isfinite(limit) and limit <= 0
        log_check(limit,bound)
    if n == 512:
        assert counts == ['-']*4
        return limit, set()
    scores = {ids: math.fsum(row[i] for row,i in zip(x,ids))/n
              for ids in product(range(width),repeat=n)}
    near(math.fsum(scores.values())/len(scores),abs(mu))
    near(math.fsum((a-abs(mu))**2 for a in scores.values())/len(scores),var)
    failed = {ids for ids,v in scores.items() if v <= EPS}
    ties = sum(abs(v) <= EPS for v in scores.values())
    assert list(map(int,counts)) == [len(failed),len(failed)-ties,ties,width**n]
    if failed:
        assert math.log10(len(failed)/len(scores)) <= limit + 1e-8
    return limit, failed


def compare(err, rows, step, group, family, fixed):
    pair = ((('Combined',fixed),('WeatherFlag',fixed)) if family == 'forecast'
            else ((fixed,'table'),(fixed,'neural')))
    section = slice(None,8) if group == 'plane' else slice(8,None)
    raw = (abs(err[pair[0]]) - abs(err[pair[1]]))[:,:,section]
    night = raw.mean(axis=1)
    folded = night.reshape(32,4,4,-1).mean(axis=(0,2))
    global_mean = raw.mean(axis=(0,1),keepdims=False)[None,:]
    for blocks in (global_mean,folded,night):
        key = (str(step),group,family,fixed,str(len(blocks)))
        yield len(blocks), check(blocks.tolist(),rows.pop(key)[4:])


def main():
    lines = (HERE/'results.txt').read_text().splitlines()[1:]
    rows, summaries = {}, {}
    for line in lines:
        f = line.split()
        if f[0]=='family':
            summaries[f[1],int(f[2])] = f
        else:
            rows[tuple(f[:5])] = f
    assert len(lines)==78 and len(rows)==72 and len(summaries)==6
    risks = {}
    states = study.base.inputs()
    table = trial.fit(*trial.training())
    for step in (2,10):
        y = states[step]
        target = field(study.material(y,'reference'))
        err = {}
        for arm,z in dict(forecast(step,y), Replay=y).items():
            err[arm,'analytic'] = field(study.material(z,'reference'))-target
            err[arm,'neural'] = field(study.material(z,'neural'))-target
            err[arm,'table'] = field(trial.table_surface(z,study.IDS,table))-target
        for g in ['plane','outside']:
            for family, names in [('forecast',['table','analytic','neural']),
                                  ('material',['Replay','Combined','WeatherFlag'])]:
                for name in names:
                    for n, risk in compare(err,rows,step,g,family,name):
                        risks.setdefault((family,n),[]).append((g,*risk))
    assert not rows
    for (family,n), data in risks.items():
        row = summaries.pop((family,n))
        assert len(data)==12
        values = [p for _,p,_ in data if math.isfinite(p)]
        upper = -math.inf
        if values:
            # Add in order, accumulating the sum in natural log space.
            upper = min(0.,np.logaddexp.reduce(np.array(values)*math.log(10))/math.log(10))
        log_check(upper,row[4])
        assert (upper < math.log10(.05)) == bool(int(row[6]))
        if n == 512:
            assert row[-2:]==['-','-']
            continue
        p,q = [len(set().union(*(fail for g,_,fail in data if g==group)))
               for group in ['plane','outside']]
        fails = p*4**n + q*8**n - p*q
        assert [fails,32**n]==list(map(int,row[-2:]))
    assert not summaries
    print('PASS angular replay of 72 assignment summaries, 6 families and all exact unions')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
