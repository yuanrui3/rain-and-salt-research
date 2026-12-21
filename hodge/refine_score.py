"""Score fixed normal choices with the original light and geometry checks."""
from itertools import product
import numpy as np
from refine import refine,residual,objective,MODES
import block_score as s
from pair_light_controls import comparison


def bits(old,new,o):
    assert len(old)==len(new)==672 and old[:352]==new[:352]
    count = 0
    for j in range(40):
        start = 352+8*j
        assert old[start:start+2]==new[start:start+2]
        p = slice(start+2,start+8)
        xor = int.from_bytes(old[p],'little')^int.from_bytes(new[p],'little')
        for k in range(16):
            if (xor>>(3*k))&7:
                x = 4*(j//2%5)+k%4-o[0]
                y = 4*(j//10)+k//4-o[1]
                assert 0<=x<17 and 0<=y<13
                count += 1
    return count


def prior():
    rows = {}
    for line in (s.HERE/'block.txt').read_text().splitlines():
        p = line.split()
        if p[:2]==['light','8'] and p[3]=='Linear':
            key = p[2],(int(p[4]),int(p[5])),int(p[6]),p[7]
            assert key not in rows
            rows[key] = float(p[-1])
    assert len(rows)==192
    return rows


def evaluate(source,o):
    ref,rough = source[:,:,:3],source[:,:,3]
    # Finish all three maps before evaluating lighting.
    streams = [refine(ref,o,m) for m in MODES]
    target,_ = s.light(ref,rough)
    rows = {}
    for mode,(data,count) in zip(MODES,streams,strict=True):
        assert bits(streams[0][0],data,o)==count
        uv,pair = s.codec.decode(data,'Linear',o)
        s.verify(data,'Linear',o,uv,pair)
        e = residual(pair,ref)
        endpoint,point,_,down = s.metrics(ref,pair)
        assert down==0
        area = np.sqrt(objective(e,'Area'))
        image,_ = s.light(pair,rough)
        values = {}
        for width in (0,5):
            scores = s.scores(target,image,width)
            s.audit(target,image,width,scores)
            for g in s.GROUPS:
                values[width,g] = scores[g][2]
        rows[mode] = (count,endpoint,point,area,values)
    return rows


def run(material,source,archive):
    for o in s.codec.ORIGINS:
        rows = evaluate(source,o)
        for k in s.KEYS:
            assert abs(rows['Original'][-1][k]-archive[material,o,*k])<=1e-12
        for mode in MODES:
            n,endpoint,point,area,values = rows[mode]
            yield ('score',material,*o,mode,n,*map(s.fmt,(endpoint,point,area)),
                   *(s.fmt(values[k]) for k in s.KEYS))
        for control in MODES[:2]:
            vals = [comparison(rows['Area'][-1][k],rows[control][-1][k]) for k in s.KEYS]
            yield 'compare',material,*o,control,*vals


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from pair_light_score import references
    data = prior()
    rows = [r for t,m,v,_ in references() if t==8 for r in run(m,v,data)]
    assert len(rows)==240
    for row in rows:
        print(*row)
