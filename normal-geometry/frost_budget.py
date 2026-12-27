"""Indexed bytes versus continuous reference quality after frost rounding."""
import numpy as np
from score import recover,stages,alt
from tile_reuse import sources,encode,decode,take,TILE
from material_record import write,read
from pair_storage import metrics
from rough_pair import measure

DEPTHS = ('continuous',*range(8,17))


def material(data,bits,alternate):
    x,_,gate = data
    if bits!='continuous':
        n = 2**bits-1
        x = np.floor(x*n+.5)/n
    if alternate:
        return alt.S.material(x,gate,'neural')
    z = stages.material(x,gate)
    return np.concatenate((z['normal'],z['rough'][...,None]),axis=-1)


def delta(field):
    return (field[:,0]-field[:,1])-(field[:,2]-field[:,3])


def quality(reference,predicted):
    a,_,dn = metrics(reference[...,:3],predicted[...,:3])
    peak,dr = measure(reference[...,3],predicted[...,3])
    before,after = delta(reference),delta(predicted)
    ratios = [(after[...,j]**2).sum()/(before[...,j]**2).sum() for j in (slice(3),3)]
    return np.array([a,peak,dn,dr,*ratios])


def passes(row):
    return int((row[:4]<=[.01,1/1024,.1,.1]).all())


def score(inputs,bits,other,active):
    ref = material(inputs,'continuous',other)[active]
    mat = material(inputs,bits,other)
    raw = write(mat[...,:3],mat[...,3])
    packed,_ = encode(raw,'indexed')
    assert decode(packed,'indexed')==raw
    pred = read(raw)
    equal = sum(take(raw,2*i*TILE,TILE)==take(raw,(2*i+1)*TILE,TILE) for i in np.flatnonzero(active).tolist())
    return raw,len(packed),equal,quality(ref,mat[active]),quality(ref,pred[active])


def main():
    known = dict(sources())
    totals = {b:[] for b in DEPTHS}
    print('arm bits bytes saving equal stage angle rough normal_error rough_error normal_ratio rough_ratio pass')
    for arm,(a,b) in recover().items():
        active = (a[2][:,:2]>0).any(axis=1)
        assert active.sum()==101
        for bits in DEPTHS:
            try:
                raw,size,equal,*scores = score(a,bits,False,active)
                check,n,k,*other = score(b,bits,True,active)
            except OverflowError as exc:
                print(arm,bits,'reject',exc)
                continue
            assert (raw,size,equal)==(check,n,k)
            if bits in (8,'continuous'):
                assert raw==known[arm+('-byte' if bits==8 else '-continuous')]
            if bits=='continuous':
                base = size
            for tag,row,oracle in zip(('input','decoded'),scores,other,strict=True):
                np.testing.assert_allclose(row,oracle,atol=1e-10,rtol=0)
                assert passes(row)==passes(oracle)
                print(arm,bits,size,base-size,equal,tag,*(f'{t:.10f}' for t in row),passes(row))
            if passes(scores[1]):
                totals[bits].append(size)
    valid = {k:sum(v) for k,v in totals.items() if len(v)==2}
    print('passing',*valid)
    if valid:
        print('smallest',min(valid.values()),*(k for k in valid if valid[k]==min(valid.values())))


if __name__=='__main__':
    main()
