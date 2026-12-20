"""Verify only v1 documentation, transform constants and filenames."""
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import re
import sys
from zipfile import ZipFile

from directory import LIMIT, directory, survey

PREFIX = 'Initial and Final Beach Profiles/'
FILES = {
    'README.txt': 'eae88e945aff4baf2aa37fe9fbb53a8e5dcd5a5841a230afb902b4cae6717004',
    'LIDAR_Initial_Final_transformation_MASTER.csv':
        '9c2be41e3de2d9efe95349109f1fe20522c4eb2df6feac67a293c8f08e1d1ef3',
    'RAW/Process_Beach_Profiles.m':
        '0a1174d2403154bf250bce9c9e22d9782d51ff89a4d3c6788205e4738ee3115f',
}


def constants(source):
    rows = re.findall(r'^\s*(xTranslation[12]|yTranslation)\s*=\s*(-?\d+)\s*;',
                      source, re.MULTILINE)
    if len(rows) != 3 or len(dict(rows)) != 3:
        raise ValueError('translation assignments')
    return tuple(int(dict(rows)[k]) for k in ('xTranslation1', 'xTranslation2', 'yTranslation'))


def table(text):
    reader = csv.reader(StringIO(text))
    header = next(reader)
    if len(header) != 3 or not all('mm' in h for h in header[1:]):
        raise ValueError('expected two millimetre offsets')
    entries = [(key, int(x), int(y)) for key, x, y in reader]
    if [key for key, x, y in entries] != [f'T{i:02}' for i in range(1, 30)]:
        raise ValueError('test order')
    return entries


def check(stream):
    data = stream.read(LIMIT+1)
    names = directory(BytesIO(data))
    missing, duplicates, unclassified = survey(names)
    assert not duplicates and not unclassified
    assert missing == [('26', phase, k) for phase in ('Initial','Final') for k in '123']
    docs = []
    with ZipFile(BytesIO(data)) as source:
        for key, digest in FILES.items():
            path = PREFIX + key
            assert names.count(path) == 1 and source.getinfo(path).file_size < 10000
            raw = source.read(path)
            assert sha256(raw).hexdigest() == digest
            docs.append(raw.decode('latin-1'))
    readme, offsets, code = docs
    records = table(offsets)
    a, b, up = constants(code)
    assert '20, 45 & 70 cm' in readme
    assert '-3628 mm' in readme and '-4128 mm' in readme
    assert (a, b, up) == (-3628, -4162, 1920)
    group = set(range(1, 10)) | set(range(19, 25))
    different = []
    for i, (key, x, y) in enumerate(records, 1):
        assert x == (-3628 if i in group else -4128) and y == up
        if x != (a if i in group else b):
            different.append(key)
    print('translations in mm', a, b, up)
    print('different by', abs(b+4128), 'mm for group', *different)
    print('processed names in group', len(set(different)-{'T26'}))
    print('documentation flags')
    for line in readme.splitlines():
        if 'half of data' in line or 'No profile' in line:
            print(line.split(':')[0].strip('# '))
    return code


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(sys.stdin.buffer)
