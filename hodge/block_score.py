"""Measure the same signed normal and light responses after a change in block origin."""
from itertools import product
from pathlib import Path
import numpy as np

import block_pair as codec
from block_reader import site,fetch
from pair_light_controls import light,scores,audit,GROUPS,comparison
from normal_pair import metrics

HERE = Path(__file__).resolve().parent
KEYS = tuple(product((0,5),GROUPS))
PAIRS = (('Linear','Chart'),('Arc','Linear'))


def verify(data,mode,origin,uv,normals):
    assert len(data)==672
    check = [site(data,mode,origin,i) for i in range(221)]
    np.testing.assert_allclose(normals,np.transpose(check,(1,0,2)),atol=1e-12,rtol=0)
    for field,texture in zip(uv,(data[:336],data[336:]),strict=True):
        check = [[fetch(texture,i//13+origin[0],i%13+origin[1],c)
                  for c in (0,1)] for i in range(221)]
        np.testing.assert_allclose(field,check,atol=1e-12,rtol=0)


def assess(reference,target,rough,mode,origin):
    data = codec.encode(reference,mode,origin)
    uv,result = codec.decode(data,mode,origin)
    verify(data,mode,origin,uv,result)
    e,d,_,down = metrics(reference,result)
    assert down==0
    image,clips = light(result,rough)
    measurements = {}
    for width in (0,5):
        vals = scores(target,image,width)
        audit(target,image,width,vals)
        for g in GROUPS:
            measurements[width,g] = vals[g]
    return e,d,clips,measurements


def outcomes(values):
    for left,right in PAIRS:
        for origin in codec.ORIGINS:
            contrasts = []
            for k in KEYS:
                v = values[left,origin][3][k][2]
                w = values[right,origin][3][k][2]
                contrasts.append(comparison(v,w))
            yield left,right,*origin,'pass' if contrasts==['win']*4 else 'fail',*contrasts


def fmt(x):
    return format(x,'.17g')


def measure(t,mat,source):
    normals,rough = source[:,:,:3],source[:,:,3]
    target,count = light(normals,rough)
    yield 'source',t,mat,*count
    values = {}
    for mode,origin in product(codec.MODES,codec.ORIGINS):
        result = assess(normals,target,rough,mode,origin)
        values[mode,origin] = result
        e,d,clips,groups = result
        yield 'normal',t,mat,mode,*origin,fmt(e),fmt(d),*clips
        for k in KEYS:
            yield 'light',t,mat,mode,*origin,*k,*map(fmt,groups[k])
    for row in outcomes(values):
        yield 'decision',t,mat,*row


def original(records):
    from pair_light_score import lines
    from pair_light_decisions import parse
    stored = parse((HERE/'pair_light.txt').read_text().splitlines())
    actual = parse(line for args in records for line in lines(*args))
    assert stored[0]==actual[0]
    for key,v in stored[1].items():
        np.testing.assert_allclose(v,actual[1][key],atol=1e-12,rtol=0)


def run():
    from pair_light_score import references
    records = list(references())
    original(records)
    for t,mat,source,_ in records:
        for row in measure(t,mat,source):
            print(*row)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
