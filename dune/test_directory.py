"""No source files needed. Check filename matching and the reported inventory."""
from io import BytesIO
from itertools import product
from directory import BASE, directory, survey
from pathlib import Path


def fixture():
    names = [f'{BASE}T{j:02}_{k}_{m}.txt'
             for j,k,m in product(range(1,30), ('Initial','Final'), range(1,4))]
    assert survey(names) == ([], [], [])
    for s in names:
        missing, duplicate, other = survey([t for t in names if t != s])
        assert not duplicate and not other and len(missing) == 1
        (i, phase, p), = missing
        assert s == f'{BASE}T{i}_{phase}_{p}.txt'
    bad = BASE+'T30_Final_1.txt'
    assert survey(names + [names[0],bad,'RAW/T01_Final_1.txt']) == (
        [], [('01','Initial','1')], [bad])
    try:
        directory(BytesIO(b'wrong file'))
    except ValueError as exc:
        assert str(exc) == 'Unexpected v1 package'
    else:
        raise AssertionError('unverified input')
    return names


def check_record():
    lines = Path(__file__).with_name('inventory.txt').read_text().splitlines()
    assert lines[0] == 'files, distinct, processed 337 337 168'
    expected = [(str(26), phase, str(j)) for phase in ('Initial','Final') for j in range(1,4)]
    assert lines[1:] == ['missing, duplicated, unclassified in processed '+str((expected, [], []))]
    assert 29*6-len(expected) == 168 == (18+8+2)*6


if __name__ == '__main__':
    fixture()
    check_record()
    print('PASS 174 single omissions, bad labels, digest rejection and recorded inventory')
