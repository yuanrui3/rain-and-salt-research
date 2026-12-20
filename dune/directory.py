"""Read only the directory of the v1 profile package in memory."""
import hashlib
from io import BytesIO
import re
import sys
from zipfile import ZipFile
from collections import Counter

LIMIT = 3571953
DIGEST = '17d0d91a37798d011c9260e320167556590be8cecb9b8b508687e88a0fbd4aa4'
BASE = 'Initial and Final Beach Profiles/ProcessedData/'


def directory(stream):
    data = stream.read(LIMIT+1)
    if len(data) != LIMIT or hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Unexpected v1 package')
    with ZipFile(BytesIO(data)) as source:
        names = [row.filename for row in source.infolist() if not row.is_dir()]
    return names


def survey(names):
    counts, other = Counter(), []
    for s in names:
        if not s.startswith(BASE):
            continue
        m = re.fullmatch(r'T(0[1-9]|1[0-9]|2[0-9])_(Initial|Final)_([123])\.txt', s[len(BASE):])
        if m:
            counts[m.groups()] += 1
        else:
            other.append(s)
    missing = [(j, t, p) for j in (f'{i:02}' for i in range(1, 30))
               for t in ('Initial','Final') for p in '123' if not counts[j,t,p]]
    return missing, [k for k in counts if counts[k] > 1], other


if __name__ == '__main__':
    names = directory(sys.stdin.buffer)
    print('files, distinct, processed', len(names), len(set(names)),
          sum(x.startswith(BASE) for x in names))
    print('missing, duplicated, unclassified in processed', survey(names))
