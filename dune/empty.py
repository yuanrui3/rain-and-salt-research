"""Check the exact zero-byte exception without opening any profile."""
from io import BytesIO
import sys
from zipfile import ZipFile

from directory import BASE, LIMIT, directory

EMPTY = {f'T05_{phase}_3.txt' for phase in ('Initial', 'Final')}
EXPECTED = {f'T{j:02}_{phase}_{line}.txt' for j in range(1, 30) if j != 26
            for line in (1,2,3) for phase in ('Initial', 'Final')}


def audit(entries):
    rows = dict(entries)
    if len(entries) != len(rows) or set(rows) != EXPECTED:
        raise ValueError('unexpected profile names')
    if any(type(n) is not int or n < 0 for n in rows.values()):
        raise ValueError('invalid size')
    if {name for name, size in entries if size == 0} != EMPTY:
        raise ValueError('unexpected empty set')
    positive = [v for v in rows.values() if v]
    return len(rows), len(positive), min(positive), max(positive)


def sizes(data):
    directory(BytesIO(data))
    with ZipFile(BytesIO(data)) as z:
        entries = [(i.filename[len(BASE):], i.file_size) for i in z.infolist()
                   if i.filename.startswith(BASE) and not i.is_dir()]
    answer = audit(entries)
    if answer != (168, 166, 11948, 18997):
        raise ValueError('directory changed')
    return answer


if __name__ == '__main__':
    print('names nonempty minimum maximum', *sizes(sys.stdin.buffer.read(LIMIT+1)))
