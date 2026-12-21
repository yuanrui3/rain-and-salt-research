"""No retuning of indices as the measurement footprint changes."""
from math import sqrt
from fractions import Fraction as F
from refine import refine,MODES
from refine_table import parse,HERE,ORIGINS,GROUPS
from refine_score import bits
from block_score import verify,codec
from pair_light_controls import light,GROUPS as LAMPS,comparison
from width import loss,difference,value,sign,certificate


def streams(source,o):
    ref,rough = source[:,:,:3],source[:,:,3]
    original,site,area = [refine(ref,o,m) for m in MODES]
    assert original==site
    images = [light(ref,rough)[0]]
    for data,count in (original,area):
        assert bits(original[0],data,o)==count
        uv,pair = codec.decode(data,'Linear',o)
        verify(data,'Linear',o,uv,pair)
        images.append(light(pair,rough)[0])
    return images,area[1]


def describe(p):
    inside,full,roots,signs = certificate(p)
    return (int(inside),int(full),''.join({-1:'-',0:'0',1:'+'}[s] for s in signs),
            ','.join(f'{a}:{b}:{m}' for a,b,m in roots) or '-',
            ','.join(map(str,p)) or '0')


def run(material,source,archive):
    values,decisions = archive
    for o in ORIGINS:
        images,n = streams(source,o)
        assert n==values[material,o,'Area'][0]
        for j,g in enumerate(GROUPS):
            target,original,area = [im[...,LAMPS[g]] for im in images]
            a,b = loss(area,target),loss(original,target)
            p = difference(a,b)
            labels = []
            for i,x in enumerate((F(0),F(1,2))):
                rms = [sqrt(value(t,x)) for t in (a,b)]
                for mode,z in zip(('Area','Original'),rms,strict=True):
                    assert abs(z-values[material,o,mode][4+2*i+j])<=1e-12
                prior = decisions[material,o,'Original'][2*i+j]
                assert comparison(*rms)==prior
                labels.extend([prior,{-1:'win',0:'tie',1:'loss'}[sign(value(p,x))]])
            yield material,*o,g,*labels,*describe(p)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from pair_light_score import references
    archive = parse((HERE/'refine.txt').read_text().splitlines())
    records = [row for t,m,v,_ in references() if t==8 for row in run(m,v,archive)]
    assert len(records)==96
    for row in records:
        print(*row)
