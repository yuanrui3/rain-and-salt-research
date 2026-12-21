"""Validate exact-output counts from scalar site swaps and quantizer decisions."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from audit_swap import candidates, evaluate, signed
from trace import inputs
from test_trace import fields
from check_writer import blocks

HERE = Path(__file__).resolve().parent
NAMES = ('Direct','Cosine','Split')
PAIRS = (('Split','Direct'),('Split','Cosine'),('Cosine','Direct'))


@lru_cache(maxsize=512)
def symbols(raw):
    coeff = blocks(np.frombuffer(raw, dtype=np.float64))
    out = {}
    # Losslessly unpacked representation of each output. Fixed block lengths.
    for method in NAMES:
        values = []
        for block in coeff[method]:
            peak = float(np.float32(np.max(np.abs(block))))
            codes = bytes(max(0,min(14,7+round(7*float(x)/peak))) if peak else 7
                          for x in block.ravel())
            values.append((peak,codes))
        out[method] = tuple(values)
    return out


def moved_inputs(normal,side,pairs):
    source,_ = fields(normal,side=='in')
    points = [(ix,d) for d in (0,1) for ix in range(221)
              if divmod(ix,13)[d] != (0 if side=='in' else (16,12)[d])]
    assert len(points)==412
    pos = {key:j for j,key in enumerate(points)}
    result = []
    for i,j in pairs:
        x = source.copy()
        for d in (0,1):
            assert ((i,d) in pos)==((j,d) in pos)
            if (i,d) in pos:
                k,l = pos[i,d],pos[j,d]
                x[k],x[l] = x[l],x[k]
        result.append(x)
    return source,result


def records(text):
    rows = {}
    lines = text.strip().splitlines()
    assert lines[0]=='pairs 145 record_bytes 214'
    assert len(lines)==222
    for line in lines[1:]:
        tag,*v = line.split()
        if v[0] in ('seconds','visits'):
            continue
        n = {'field':3,'pair':5,'scope':1}[tag]
        key = (tag,*v[:n])
        assert key not in rows
        rows[key] = v[n:]
    assert len(rows)==218
    return rows


def check():
    pairs,_ = candidates()
    old = {tuple(s.split()[:5]):int(s.split()[8]) for s in
           (HERE/'swap.txt').read_text().splitlines()[2:-1]}
    rows = records((HERE/'reencode.txt').read_text())
    indices = set(range(len(pairs)))
    assert len(indices)==145 and len(old)==162
    misses,altered,losses = {},{},set()
    for t,mat,n in inputs():
        for side in ('out','in'):
            key = (str(t),mat,side)
            orig,shifted = moved_inputs(n,side,pairs)
            initial = symbols(orig.tobytes())
            changed = {j for j,x in enumerate(shifted) if not np.array_equal(x,orig)}
            match = {c:{j for j in changed if symbols(shifted[j].tobytes())[c]==initial[c]}
                     for c in NAMES}
            common = set.intersection(*match.values())
            fields_expected = [145-len(changed),len(changed),
                               *(len(match[k]) for k in NAMES),len(common)]
            assert rows.pop(('field',*key))==list(map(str,fields_expected))
            true = evaluate(n,pairs,side)
            if key[1:]==('analytic','out'):
                misses[t] = changed-common
                altered[t] = changed
            for a,b in PAIRS:
                c, = [m for m in NAMES if m!=a and m!=b]
                diff = true[a]-true[b]
                flips = {j for j,x in enumerate(diff[1:]) if signed(x)*signed(diff[0])==-1}
                assert len(flips)==old.pop((*key,a,b)) and flips<=changed
                if key==('12','analytic','out') and a=='Split':
                    assert signed(diff[0])==-1
                    losses.update(flips)
                both = match[a]&match[b]
                row = (len(flips),len(both),len(flips&both),c,len(match[c]),len(flips&match[c]))
                assert rows.pop(('pair',*key,a,b))==list(map(str,row))
    assert len(misses)==9 and len(losses)==8 and not old
    for panel in ([12],list(misses)):
        changed = set.union(*(altered[t] for t in panel))
        caught = set.union(*(misses[t] for t in panel))
        assert caught<=changed
        record = (145-len(changed),len(changed),145-len(changed),len(changed-caught),
                  len(losses),len(losses-caught))
        assert rows.pop(('scope',str(len(panel))))==list(map(str,record))
    assert not rows
    print('PASS 54 field records, 162 pairs, all unrestricted reversals, one and nine visits')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
