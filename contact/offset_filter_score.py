"""Evaluate fixed bilinear samples and the lighting error decomposition."""
from fractions import Fraction
import numpy as np
from offset_filter import check_sample
from offset_light import energy, lamps, margin
from offset_light_score import contrast, direct
from offset_slope import encode_pair
import offset_material_score

EPS = 1e-12


def codes(normal,fmt):
    x,y,z = map(float,normal)
    assert z>0 and max(abs(x),abs(y))<=(.21+EPS)*z
    divisor = Fraction(z) if fmt=='S' else Fraction(1)
    scale = 127 if fmt=='U' else 508
    def quantize(t):
        k = int(scale*abs(Fraction(t))/divisor+Fraction(1,2))
        assert 0<=k<=127
        if fmt!='S':
            p,q = abs(t).as_integer_ratio()
            assert k==(2*p*scale+q)//(2*q)
        return 127-k if t<0 else 127+k
    a,b = quantize(x),quantize(y)
    if fmt=='S':
        assert 256*a+b==encode_pair(normal,8)
    return (a-127)/scale,(b-127)/scale


def unit(v):
    length = np.linalg.norm(v,axis=-1,keepdims=True)
    assert np.all(length>0)
    return v/length


def lift(pair,slope):
    if slope:
        return unit(np.column_stack((pair,np.ones(len(pair)))))
    rad = 1-np.sum(pair**2,axis=-1)
    assert np.all(rad>=0)
    return np.column_stack((pair,np.sqrt(rad)))


def branch(n):
    margin(n)
    data = [n,n[:,:2]/n[:,2:],n[:,:2]]
    data.extend(np.array([codes(v,k) for v in n]) for k in 'SXU')
    ref,s,x,qs,qx,qu = np.split(check_sample(np.column_stack(data)),[3,5,7,9,11],axis=1)
    return np.stack([unit(ref),lift(s,True),lift(x,False),lift(qs,True),
                     lift(qx,False),lift(qu,False)])


def metrics(groups,affected):
    ref,plain,stored = groups
    lower = margin(groups)
    for n in groups:
        assert np.all(abs(contrast(n)[~affected])<=EPS)
        assert not contrast(n[[0,0]]).any()
        np.testing.assert_array_equal(contrast(n[::-1]),-contrast(n))
    d,p,q = map(contrast,groups)
    delta = np.stack((d,q-d,p-d,q-p))
    predicted = energy(delta)
    rms = np.sqrt(predicted.mean(axis=1))
    weights = energy(np.eye(3))
    cross = 2*np.mean((delta[2]*delta[3])@weights)
    assert abs(rms[1]**2-rms[2]**2-rms[3]**2-cross)<=EPS
    samples = []
    for lamp in lamps():
        a,b,c = (direct(v,lamp) for v in (ref,plain,stored))
        sample = np.stack([a,c-a,b-a,c-b])
        np.testing.assert_allclose(sample,delta@lamp,rtol=0,atol=EPS)
        samples.append(sample)
    measured = np.mean(np.square(samples),axis=0)
    np.testing.assert_allclose(predicted,measured,rtol=0,atol=EPS)
    np.testing.assert_allclose(rms,np.sqrt(measured.mean(axis=1)),rtol=0,atol=EPS)
    assert abs(2*np.mean([a[2]*a[3] for a in samples])-cross)<=EPS
    return (*rms,cross,lower)


def score(n,mask):
    assert n.shape==(2,2,221,3) and mask.shape==(221,)
    affected = check_sample(mask[:,None])[:,0]>0
    cells = affected.reshape(4,192)
    assert np.all(cells==cells[0])
    channels = np.array([[branch(n[i,j]) for j in range(2)] for i in range(2)])
    fields = np.moveaxis(channels,2,0)
    rows = {k:metrics(fields[[0,1 if k=='S' else 2,i]],affected)
            for i,k in enumerate('SXU',3)}
    assert rows['X'][2]==rows['U'][2]
    return int(cells[0].sum()),rows


def collect():
    output = {}
    counts = set()
    def observe(order,name,z,fields,other,inside,emerged):
        assert inside.sum()==73 and len(inside)==221
        for label,source in [('Primary',fields),('Independent',other)]:
            count,rows = score(source[...,:3],inside)
            counts.add(count)
            if name=='linear':
                assert all(row[:5]==(0.,)*5 for row in rows.values())
            output[label,order,name] = rows
    offset_material_score.collect(observe)
    assert len(counts)==1 and len(output)==12
    return counts.pop(),output


def decision(rows):
    s,x,u = (rows[k][1] for k in 'SXU')
    return min(rows['S'][0],u)-s>EPS,('S' if x-s>EPS else 'X' if s-x>EPS else 'tie')


def report(count,output):
    print('# Bilinear sampling at equal payload\n')
    print(f'Of 192 cells, {count} touched the stamp. All 768 samples contribute. '
          'The [protocol](OffsetFilterPlan.md) compares bounded slopes (S), bounded transverse '
          'components (X) and full-range transverse components (U). Each uses two bytes. '
          'The four RMS columns measure diffuse contrast. The signed cross term uses squared units.\n')
    for label in ('Primary','Independent'):
        print(f'## {label} evaluation\n')
        print('| Order | Material | Format | Signal | Total error | Interpolation | Storage | Cross term | Min margin |')
        print('|---|---|---|---:|---:|---:|---:|---:|---:|')
        for (ev,order,name),rows in output.items():
            if ev==label:
                for fmt,row in rows.items():
                    print('| '+' | '.join([order,name,fmt,*(f'{x:.12f}' for x in row)])+' |')
        print('\n| Order | Material | S below signal and U | Lower error at bounded range |')
        print('|---|---|---|---|')
        wins = []
        for (ev,order,name),rows in output.items():
            if ev==label:
                passed,winner = decision(rows)
                if name=='neural':
                    wins.append(passed)
                print(f'| {order} | {name} | {"yes" if passed else "no"} | {winner} |')
        assert len(wins)==2
        print(f'\nThe neural comparison {"met" if all(wins) else "missed"} the two-order criterion.\n')
    count = sum(decision(rows)!=decision(output['Independent',o,m])
                for (ev,o,m),rows in output.items() if ev=='Primary')
    print(f'Evaluator decisions differed in {count} of six order and material combinations. '
          'This synthetic test does not measure hardware filtering or visibility.\n')
    print('Run `python contact/offset_filter_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
