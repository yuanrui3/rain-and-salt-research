"""Count candidate camera triplets from names only. Never open ZIP members."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile

DIGEST = '1926f57c21ecef99c8cd95d03e4d2002bdba01991b6478591b3cb4ce3966d409'
CAMERAS = ('east', 'middle', 'west')


def counts(names):
    if len(names) != len(set(names)):
        raise ValueError('duplicate archive path')
    totals = Counter()
    for name in names:
        if name.startswith('data_archive/season2018/') and name.lower().endswith('.jpg'):
            match = re.fullmatch(r'data_archive/season2018/cam_(east|middle|west)/DSC[0-9]{5}[.]JPG', name)
            if not match:
                raise ValueError('unexpected image path')
            totals[match[1]] += 1
    result = tuple(totals[k] for k in CAMERAS)
    return result, min(result)


def audit(stream):
    stream.seek(-13283, 2)
    data = stream.read(13283)
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError('unexpected directory or footer')
    with ZipFile(BytesIO(data)) as archive:
        names = archive.namelist()
    assert len(names) == 116
    assert counts(names) == ((31, 32, 32), 31)
    print('PASS 2018 east 31, middle 32, west 32. At most 31 disjoint triplets.')


def test():
    names = [f'data_archive/season2018/cam_{cam}/DSC{i:05d}.JPG'
             for cam, n in zip(CAMERAS, (3, 2, 5)) for i in range(n)]
    old = 'data_archive/season2017/3Cameras/DSC00001.JPG'
    assert counts(names+[old]) == ((3, 2, 5), 2)
    assert counts(names[:3]) == ((3, 0, 0), 0)
    for item in (names[0], names[0].replace('east', 'north'), names[0].replace('DSC', 'date')):
        try:
            counts(names+[item])
        except ValueError:
            continue
        raise AssertionError('ambiguous name accepted')
    print('PASS synthetic camera inventory and exclusion checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    if len(sys.argv) == 1:
        test()
    elif len(sys.argv) == 2:
        with Path(sys.argv[1]).open('rb') as handle:
            audit(handle)
    else:
        raise SystemExit('Supply at most one local archive path')
