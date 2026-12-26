"""Post hoc explanation for unchanged code groups on the fitted grid."""
from fractions import Fraction
from pathlib import Path
import numpy as np
from joint_score import tables
from normal_cells import quantize, unit
from normal_cells_audit import integer

edge = Fraction(253,254)
assert edge*127==Fraction(253,2)
above = float(edge)
if Fraction(above)<edge:
    above = float(np.nextafter(above,1.))
below = float(np.nextafter(above,0.))
assert Fraction(below)<edge<Fraction(above)
for x,k in ((above,127),(below,126)):
    assert integer(x,'B')==quantize(x,'B')==k

text = Path(__file__).with_name('TwoChannelResults.md').read_text()
for mode in ('neural','analytic'):
    primary,check = tables(mode)
    for data in (primary,check):
        assert data.shape==(16,256,4)
        raw = data[:,:,:3].reshape(-1,3)
        assert Fraction(float(min(raw[:,2])))>edge
        codes = np.array([[integer(x,'B') for x in row] for row in raw])
        assert np.all(codes[:,2]==127)
        restored = np.column_stack((codes[:,:2],np.full(len(raw),127)))
        np.testing.assert_array_equal(restored,codes)
        np.testing.assert_array_equal(unit(restored/127),unit(codes/127))
    rows = [r.strip('|').split('|') for r in text.splitlines()
            if r.startswith('| '+mode+' |') and r.count('|')==10]
    assert len(rows)==16
    for i,row in enumerate(rows):
        assert int(row[1])==i and all(float(v)==0 for v in row[3:6])
        assert row[6].strip()==f'{min(primary[i,:,2]):.12f}'
    print(mode,'minimum z',min(primary[:,:,2].flat),'all z codes equal 127')
print('Constant third code verified on both evaluators.')
