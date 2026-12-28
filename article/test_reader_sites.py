"""Check the geometry against archived rows and the two-column reader note."""
from pathlib import Path
from fractions import Fraction
from reader_sites import check, read, unique

def check_text(root):
    shared, union, diff, conditional = check(root)
    doc = (root/'article/ReaderAction.md').read_text()
    assert f'Only {shared} belong to both groups.' in doc
    assert union-shared == diff == 74
    assert f'Each group has {diff//2} sites missing from the other.' in doc
    assert f'**{conditional} mm**' in doc and conditional == Fraction(24,56)/4
    assert 'its conditional mean is unavailable.' in doc
    order = read(root,'footprint/foot-boundary.txt')
    omission = read(root,'contact/results.txt')[:11]
    for t in (10,12):
        row = unique(order,t,11)
        assert f'| Reverse the event order | {t} s | {row[3]} | {row[2]} | {row[7]} |' in doc
        row = unique(omission,t,9)
        joint_changes = int(row[3])-int(row[5])
        assert f'| Omit the early stamp | {t} s | {row[4]} | {row[3]} | {joint_changes} |' in doc
    from reader_outside import rows
    table = list(rows(root))
    assert len(table)==9
    for t in ('10','12','13'):
        cells=[]
        for k in ('film','rough','normal'):
            (low,high), = [(a,b) for time,name,a,b in table if (time,name)==(t,k)]
            assert f'{float(low)*100:.2f}'==f'{float(high)*100:.2f}'
            cells.append('0%' if high==0 else f'{float(high)*100:.2f}%')
        assert '| '+t+' s | '+' | '.join(cells)+' |' in doc
    assert '45.66% of the summed normal distances' in doc
    assert '51/147' in doc and Fraction(51,147)==Fraction(17,49)
    for name in ('ReaderSitePlan.md','reader_sites.py','../contact/Plan.md','../footprint/Boundary.md'):
        assert f']({name})' in doc and (root/'article'/name).is_file()

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_text(Path(__file__).resolve().parents[1])
    print("PASS cross-study site counts and conditional means")
