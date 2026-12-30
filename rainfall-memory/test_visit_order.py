"""Synthetic check that static fit agreement does not certify forecast inputs."""
from fractions import Fraction as Q
from archive import collect
from forecast import score
from report import analyze


def make(swap):
    rows = []
    for soil in ('Loam (L)', 'Loamy sand (LS)', 'Sandy loam (SL)'):
        for prep in (1, 2, 3):
            for t in range(4, 9):
                source = 11-t if swap and soil == 'Loamy sand (LS)' and prep == 2 and t in (5,6) else t
                h = (1,2,3,2,1)[source-4]
                a = (1,1,2,3,3)[source-4]
                for i in range(3):
                    rows.append(f'{soil},{t},1,500,0.2,{prep},{i+1},{a}.{i},{h}.{i}')
    header = 'textural_classification,rainfall_simulation,rep,wavelength,reflectance,roughness_state,roughness_rep,T3D,HSD'
    return collect([header, *reversed(rows)], version_one=True)


def check():
    n, left = make(False)
    m, right = make(True)
    assert n == m == 135
    assert {key for key in left if left[key] != right[key]} == {('LS','R2',t) for t in (5,6)}
    assert analyze(n, left)[0] == analyze(m, right)[0]
    before, after = [score(grid, 1)[0] for grid in (left, right)]
    for table, sums in [(before, (0,45,0,18,0)), (after, (2,44,2,19,6))]:
        assert len(table) == 27
        assert tuple(map(sum, zip(*table.values()))) == sums
    changed = {key for key in before if before[key] != after[key]}
    assert changed == {(soil, 'R2', t) for soil in ('L','LS','SL') for t in (6,7)}
    for soil, scale in [('L', Q(1,2)), ('LS', Q(1)), ('SL', Q(1,2))]:
        for t in (6,7,8):
            assert after[soil,'R2',t][4] == scale*(2,1,0)[t-6]


if __name__ == '__main__':
    check()
    print('PASS static agreement and changed transfer errors')
