"""Compare bounded slope words with the continuous diffuse contrast."""
from contextlib import redirect_stdout
from io import StringIO
from math import sqrt
from pathlib import Path
import numpy as np
import offset_light_score as previous
from offset_light import energy, lamps, margin
from offset_slope import encode_pair, decode_pair, bound

EPS = 1e-12


def checked(v,bits):
    word = encode_pair(v,bits)
    decoded = decode_pair(word,bits)
    m = (2**bits-2)//2
    numer,denom = float(v[2]).as_integer_ratio()
    pair = []
    for component in v[:2]:
        p,q = float(component).as_integer_ratio()
        a,b = abs(p)*denom*4*m,q*numer
        k,r = divmod(a,b)
        k += int(2*r>=b)
        pair.append(-k if p<0 else k)
    i,j = pair
    assert word == (i+m)*2**bits+(j+m)
    length = sqrt(i*i+j*j+16*m*m)
    assert max(abs(a-b/length) for a,b in zip(decoded,(i,j,4*m),strict=True)) <= EPS
    assert encode_pair(decoded,bits)==word
    if v[0]==v[1]==0:
        assert decoded==(0,0,1)
    return word,decoded


def score(n,inside,bits):
    assert n.shape==(2,2,len(inside),3) and inside.dtype==np.bool_ and inside.any()
    words = np.empty(n.shape[:-1],dtype=np.int64)
    q = np.empty_like(n,dtype=float)
    for pos in np.ndindex(words.shape):
        words[pos],q[pos] = checked(n[pos],bits)
    lower = min(margin(n),margin(q))
    ceiling = bound(bits)
    assert np.max(np.linalg.norm(n-q,axis=-1)) <= ceiling/4+EPS
    for rows in (n,q):
        np.testing.assert_array_equal(previous.contrast(rows[::-1]),-previous.contrast(rows))
        assert not previous.contrast(rows[[0,0]]).any()
    d,s = previous.contrast(n),previous.contrast(q)
    vec = np.stack((d,s,s-d))
    assert np.all(abs(vec[:,~inside])<=EPS)
    peak = float(np.max(np.linalg.norm(s-d,axis=-1)))
    assert peak<=ceiling+EPS
    predicted = energy(vec)
    rms = np.sqrt(np.mean(predicted[:,inside],axis=1))
    samples = []
    for lamp in lamps():
        u,v = previous.direct(n,lamp),previous.direct(q,lamp)
        sample = np.stack((u,v,v-u))
        np.testing.assert_allclose(sample,vec@lamp,rtol=0,atol=EPS)
        samples.append(sample**2)
    observed = np.mean(samples,axis=0)
    np.testing.assert_allclose(observed,predicted,rtol=0,atol=EPS)
    other = np.sqrt(np.mean(observed[:,inside],axis=1))
    np.testing.assert_allclose(other,rms,rtol=0,atol=EPS)
    assert (rms[0]-rms[2]>EPS)==(other[0]-other[2]>EPS)
    return (lower,*rms,ceiling,peak),words


def collect():
    old = previous.collect()
    stream = StringIO()
    with redirect_stdout(stream):
        previous.report(old)
    assert stream.getvalue()==Path(__file__).with_name('OffsetLightResults.md').read_text()
    rows = {}
    differences = {}
    def observe(order,name,z,fields,other,inside,emerged):
        assert inside.sum()==73 and len(inside)==221
        for bits in (8,11,12):
            codes = []
            for label,source in [('Primary',fields),('Independent',other)]:
                row,words = score(source[...,:3],inside,bits)
                assert abs(row[1]-old[label,order,name][1])<=EPS
                if name=='linear':
                    assert row[1:4]==(0,0,0) and row[-1]==0
                rows[label,order,name,bits] = row
                codes.append(words)
            differences[order,name,bits] = int(np.count_nonzero(codes[0]!=codes[1]))
    previous.continuous.collect(observe)
    assert len(rows)==36 and len(differences)==18
    return rows,differences


def success(row):
    return row[1]-row[3]>EPS


def report(rows,differences):
    print('# Diffuse contrast with two bounded slopes\n')
    print('The [protocol](OffsetSlopePlan.md) tests 8, 11 and 12 bits per slope. '
          'RMS values average over 73 sites and the lamp cone. Peak is the largest '
          'contrast vector error. The bound applies to both peak and RMS error. '
          'Pass means the error RMS is below the signal RMS by more than 10⁻¹².\n')
    for label in ('Primary','Independent'):
        print('## '+label+' evaluator\n')
        print('| Order | Material | Bits each | Lamp margin | Signal RMS | Decoded RMS | Error RMS | Bound | Peak | Pass |')
        print('|---|---|---:|---:|---:|---:|---:|---:|---:|---|')
        for (ev,order,name,bits),row in rows.items():
            if ev==label:
                cells = [order,name,str(bits),*(f'{x:.12f}' for x in row),'yes' if success(row) else 'no']
                print('| '+' | '.join(cells)+' |')
        passed = all(success(rows[label,o,'neural',8]) for o in ('stamp first','wash first'))
        print(f'\nThe neural two-byte comparison {"met" if passed else "missed"} the criterion in this evaluation.\n')
    disagreements = sum(success(rows[('Primary',)+k])!=success(rows[('Independent',)+k]) for k in differences)
    print(f'The evaluators differed on {sum(differences.values())} of {len(differences)*884} packed words '
          f'and {disagreements} of 18 decisions. The constant control has zero signal, so it cannot pass.\n')
    print('This synthetic test excludes specular light, texture filtering and display perception. '
          'Payload width alone does not measure engine storage.\n')
    print('Run `python contact/offset_slope_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
