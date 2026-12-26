"""Check all report denominators, zero requirements and the analytic rounding loss."""
from pathlib import Path


def verify(text):
    sites = 17*13
    histories = 2*2*9
    expected = {
        'Composition records': sites*histories,
        'Discrete depths (units)': sites*histories*256,
        'Scalar depths (mm)': sites*histories,
        'Vector depths (mm)': sites*histories*4,
        'Record flags': histories*4,
        'Scalar contrasts (mm)': sites*histories//2,
        'Vector contrasts (mm)': sites*histories*2,
        'Original scalar helper (mm)': sites*4*7,
    }
    control = 'Single wash control (mm)'
    rows = [line.strip('|').split('|') for line in text.splitlines() if line.startswith('| ')][1:]
    assert len(rows)==len(expected)+1
    for row in rows:
        key,n,bad,err,where = [x.strip() for x in row]
        if key==control:
            assert (int(n),int(bad),float(err),where)==(256,128,1/32,'(1,)')
        elif key=='Original scalar helper (mm)':
            assert int(n)==expected.pop(key)
            assert (int(bad),float(err),where)==(4*sites,1/16,'(False, 7, False, -8, -6)')
        else:
            assert int(n)==expected.pop(key)
            assert int(bad)==0 and float(err)==0 and where=='—'
    assert not expected and 'archive missed the prescribed initial-depth comparison' in text


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(Path(__file__).with_name('WashTransferResults.md').read_text())
    print('Counts, helper failure and half-unit control reproduced.')
