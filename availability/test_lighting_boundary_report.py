"""Check fold coverage, manipulation outcomes and reported ranges."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify(raw,text):
    ids = tuple(map(str,range(4)))
    materials = ('lookup','neural')
    expected = set(product(ids,('arrival','labels'),('Combined','WeatherFlag'),materials))
    controls = set(product(ids,materials))
    scores = dict(errors=[],interactions=[],controls=[])
    for line in raw.splitlines()[1:]:
        row = line.split()
        if row[0]=='control':
            controls.remove(tuple(row[1:3]))
            scores['controls'].append(D(row[3]))
            continue
        expected.remove(tuple(row[:4]))
        frost,interaction,target,err=map(D,row[4:])
        if row[1]=='labels':
            assert frost==interaction==0 and min(target,err)>0
            scores['errors'].append(err)
        else:
            assert target==0
            if row[2]=='WeatherFlag':
                assert frost==interaction==err==0
            else:
                assert min(frost,interaction)>0
                scores['interactions'].append(interaction)
    assert not expected and not controls
    for name,items in scores.items():
        assert min(items)>0 and len(items)==(16 if name=='errors' else 8)
        assert f'{min(items):.4f} to {max(items):.4f}' in text
    assert 'bitwise identical' in text and '128 invented nights' in text


if __name__=='__main__':
    verify((HERE/'lighting_boundary.txt').read_text(),(HERE/'LightingBoundary.md').read_text())
    print('PASS manipulation coverage, controls and reported extrema')
