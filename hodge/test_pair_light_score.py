"""Check the scoring pipeline with unrelated arrays only."""
from itertools import product
import numpy as np
from normal_pair import MODES, encode, decode, metrics
from pair_light_decisions import TIMES, MATERIALS, parse, report
from pair_light_score import lines
from pair_light_audit import check_records, decisions


def reject(function,*args):
    try:
        function(*args)
    except (AssertionError,ValueError,KeyError):
        return
    raise AssertionError('accepted altered input')


def invented():
    rng = np.random.default_rng(947)
    n = rng.normal(size=(2,221,3))
    n[...,:2] *= .12
    n[...,2] = 1.
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    r = rng.uniform(.12,.8,size=(2,221,1))
    return np.concatenate((n,r),axis=-1)


def fabricate(source):
    normals = source[...,:3]
    archive = {}
    for name in MODES:
        args = (name,'Split',False)
        rebuilt = decode(encode(normals,*args),*args)
        archive[8,'analytic','Split','out',name] = metrics(normals,rebuilt)
    base = list(lines(8,'analytic',source,archive))
    assert len(base)==146
    bad = dict(archive)
    bad[8,'analytic','Split','out','Arc'] = (2.,2.,2.)
    reject(list,lines(8,'analytic',source,bad))
    return [s.replace(' 8 analytic ',f' {t} {m} ') for t,m in product(TIMES,MATERIALS) for s in base]


def run():
    source = invented()
    rows = fabricate(source)
    clips,data = parse(rows)
    check_records(source,clips,data,8,'analytic')
    summary = list(report(clips,data))
    decisions(data,clips,summary)
    for updates in (rows[1:], rows+[rows[-1]], rows[:-1]):
        reject(parse,updates)
    for index,field,value in ((0,-1,'12000'),(2,4,'2'),(2,-1,'nan'),(2,-1,'9'),(2,-2,'-1')):
        edited = list(rows)
        parts = edited[index].split()
        parts[field] = value
        edited[index] = ' '.join(parts)
        reject(parse,edited)
    damaged = dict(data)
    damaged[8,'analytic','Separate',0,'1'] = (0.,0.,0.)
    reject(check_records,source,clips,damaged,8,'analytic')
    for i in (0,2,5,8,12,54,-1):
        altered = summary.copy()
        altered[i] = altered[i].rsplit(' ',1)[0]+' 99'
        reject(decisions,data,clips,altered)
    twin = np.broadcast_to([0.,0.,1.,.2],(2,221,4))
    flat = fabricate(twin)
    counts,scores = parse(flat)
    check_records(twin,counts,scores,8,'analytic')
    assert all(not any(v) for v in scores.values())
    result = list(report(counts,scores))
    assert result[0]=='primary Linear Chart fail'
    decisions(scores,counts,result)
    print('PASS two invented archives, 2100 scores each, ties, independent decoder and corruptions')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
