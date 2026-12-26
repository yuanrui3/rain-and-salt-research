"""Audit the offset comparison after per-component byte storage."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
import numpy as np
import offset_material_score as continuous
from offset_codes import categories, direct, effect, encode


def linear_bytes(z):
    result = []
    for depth in z.flat:
        y = (9+42*Fraction(float(depth)))/100
        result.append(int(255*y+Fraction(1,2)))
    return np.asarray(result).reshape(z.shape)


def summarize(codes,inside,emerged,linear):
    delta = effect(codes)
    assert not delta[~inside].any() and not (emerged & ~inside).any()
    peaks = tuple(map(int,np.max(np.abs(delta),axis=0)))
    if linear:
        assert peaks[:3]==(0,0,0) and peaks[3]<=1
    groups = []
    for mask in (inside,emerged,inside & ~emerged):
        counts = categories(delta,mask)
        assert counts==direct(codes,mask)
        groups.append(counts)
    assert groups[0]==tuple(a+b for a,b in zip(groups[1],groups[2]))
    return groups,peaks


def collect():
    inputs = {}
    def observe(order,name,*values):
        assert (order,name) not in inputs
        inputs[order,name] = values
    result = continuous.collect(observe)
    out = StringIO()
    with redirect_stdout(out):
        continuous.report(result)
    assert out.getvalue()==Path(__file__).with_name('OffsetMaterialResults.md').read_text()
    assert len(inputs)==6
    rows = {}
    for key,(z,fields,other,inside,emerged) in inputs.items():
        assert fields.shape==other.shape==(2,2,221,4)
        assert (inside.sum(),emerged.sum())==(73,30)
        a,b = encode(fields),encode(other)
        linear = key[1]=='linear'
        mismatch = int(np.count_nonzero(a!=b))
        rational = None
        if linear:
            expected = linear_bytes(z)
            rational = tuple(int(np.count_nonzero(c[...,3]!=expected)) for c in (a,b))
        rows[key] = (summarize(a,inside,emerged,linear),summarize(b,inside,emerged,linear),
                     mismatch,rational)
    return rows


def report(rows):
    print('# Stamp contrasts after byte storage\n')
    print('The [protocol](OffsetCodesPlan.md) rounds each branch before subtraction. '
          'Categories are mutually exclusive. The dry subgroup starts dry without '
          'the stamp. The wet subgroup starts wet in both branches.\n')
    def line(values):
        print('| '+' | '.join(map(str,values))+' |')
    any_difference = any(v[2] for v in rows.values())
    for index in range(2 if any_difference else 1):
        print('## '+('Independent' if index else 'Primary')+' evaluation\n')
        print('| Order | Material | Sites | Roughness only | Normal only | Both | Neither |')
        print('|---|---|---|---:|---:|---:|---:|')
        for key,value in rows.items():
            groups,_ = value[index]
            for label,counts in zip(('all 73','dry 30','wet 43'),groups,strict=True):
                line((*key,label,*counts))
        passed = all(rows[o,'neural'][index][0][0][2]>=37 for o in ('stamp first','wash first'))
        print('\nThe neural comparison '+('met' if passed else 'missed')+
              ' the joint majority criterion across both orders.\n')
        print('Maximum absolute changes in code units follow.\n')
        print('| Order | Material | Normal x | Normal y | Normal z | Roughness |')
        print('|---|---|---:|---:|---:|---:|')
        for key,value in rows.items():
            line((*key,*value[index][1]))
        print()
    print('## Agreement checks\n')
    print('Each comparison covers 3,536 component bytes. The last two columns compare '
          '884 linear roughness bytes against exact rational evaluation.\n')
    print('| Order | Material | Evaluator disagreements | Primary vs rational | Independent vs rational |')
    print('|---|---|---:|---:|---:|')
    for key,(_,_,diff,rational) in rows.items():
        line((*key,diff,*(rational or ('—','—'))))
    print('\nThe linear control can change by one code through rounding alone. '
          'The comparison does not measure visibility. Run `python contact/offset_codes_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
