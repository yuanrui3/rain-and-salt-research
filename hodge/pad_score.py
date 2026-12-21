"""Paired intervention on block candidate scoring, with fixed samples."""
import numpy as np
import block_score as s
import pad


def evaluate(source,mode,origin):
    ref,rough = source[:,:,:3],source[:,:,3]
    target,_ = s.light(ref,rough)
    old,new,count = pad.encode(ref,mode,origin)
    fields,values = [],[]
    for blob in (old,new):
        uv,decoded = s.codec.decode(blob,mode,origin)
        s.verify(blob,mode,origin,uv,decoded)
        fields.append(uv)
        image,_ = s.light(decoded,rough)
        row = {}
        for mm in (0,5):
            measured = s.scores(target,image,mm)
            s.audit(target,image,mm,measured)
            for group in s.GROUPS:
                row[mm,group] = measured[group][2]
        values.append(row)
    changed = np.any(fields[0]!=fields[1],axis=(0,2)).reshape(17,13)
    assert not changed[3:14,3:10].any()
    return (count,changed.sum(),changed[1:-1,1:-1].sum()),values


def archive():
    rows = {}
    for line in (s.HERE/'block.txt').read_text().splitlines():
        p = line.split()
        if p[:3]==['light','8','analytic'] and p[3] in ('Linear','Chart'):
            key = p[3],(int(p[4]),int(p[5])),(int(p[6]),p[7])
            assert key not in rows
            rows[key] = float(p[-1])
    assert len(rows)==128
    return rows


def measure(source,prior):
    for origin in s.codec.ORIGINS:
        scores = {}
        for mode in ('Linear','Chart'):
            changes,scores[mode] = evaluate(source,mode,origin)
            yield 'change',*origin,mode,*changes
        for k in s.KEYS:
            row = []
            for i in range(2):
                a,b = (scores[m][i][k] for m in ('Linear','Chart'))
                if i==0:
                    pair = [prior[m,origin,k] for m in ('Linear','Chart')]
                    np.testing.assert_allclose([a,b],pair,atol=1e-12,rtol=0)
                    assert s.comparison(a,b)==s.comparison(*pair)
                row.extend((s.fmt(a),s.fmt(b),s.fmt(a-b),s.comparison(a,b)))
            yield 'contrast',*origin,*k,*row


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from pair_light_score import references
    source, = [v for t,m,v,_ in references() if t==8 and m=='analytic']
    for row in list(measure(source,archive())):
        print(*row)
