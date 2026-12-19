"""Optional local metadata check. No network calls, sample fits or intensity parsing."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import re
import sys
from zipfile import ZipFile
import numpy as np

from screen import Frame, geometry, jacobian, ranks, separate, POWERS, require

EXPECTED = 'f65536742af31db3cac8abe00ff95d0e1271febd6f6d62a26a0aaa06f15bb863'


def times(info):
    items = re.findall(rb'(?m)^\s*(\d\d) : (\d\d/\d\d/\d{4} \d\d:\d\d:\d\d)\s*$', info)
    require([int(i) for i, _ in items] == list(range(1, 31)), 'scan inventory')
    dates = [datetime.strptime(d.decode('ascii'), '%m/%d/%Y %H:%M:%S') for _, d in items]
    return [int((d-dates[0]).total_seconds()) for d in dates]


def read_geometry(lines):
    def fields(row, name):
        values = row.split()
        require(len(values) == 4 and values[0] == name, 'metadata row')
        return tuple(map(float, values[1:]))
    header = fields(next(lines), b'Exposure')
    lights, views = [], set()
    for row in lines:
        if not row.strip():
            continue
        require(row[:1] == b'F', 'unexpected row marker')
        lights.append(fields(next(lines), b'L'))
        views.add(fields(next(lines), b'V'))
    require(len(views) == 1 and len(lights) > 0, 'view changes within sweep')
    return header, views.pop(), tuple(lights)


def inspect(raw):
    require(sha256(raw).hexdigest() == EXPECTED, 'unrecognized archive')
    rows = []
    with ZipFile(BytesIO(raw)) as z:
        offsets = times(z.read('sample26/tvBrdf-info.txt'))
        print('scans', len(offsets), 'elapsed seconds', offsets[-1])
        print('spacing seconds and counts', sorted(Counter(np.diff(offsets).tolist()).items()))
        for t, seconds in enumerate(offsets, 1):
            for c in range(1, 5):
                name = f'sample26/tvBrdf-data/scan{t:02}_brdf_camera{c}_allexposures.txt'
                with z.open(name) as stream:
                    rows.append(Frame(t, c, seconds, *read_geometry(iter(stream))))
    print('files', len(rows), 'exposure schedules', len({r.exposures for r in rows}))
    print('light counts', sorted({len(r.lights) for r in rows}))
    print('distinct views and sweeps', len({r.view for r in rows}), len({r.lights for r in rows}))
    for kind, data in [('views', {r.view for r in rows}), ('lights', {l for r in rows for l in r.lights})]:
        vectors = np.array(sorted(data))
        print(kind, 'nonpositive z', int(sum(vectors[:, 2] <= 0)),
              'above length tolerance', int(sum(abs(np.linalg.norm(vectors, axis=1)-1) > 1e-5)))
    try:
        v, l = geometry(rows)
    except ValueError as exc:
        print('geometry rejected', exc)
        return
    train, held, removed = separate(v, l)
    print('fit held removed', len(train), len(held), len(removed))
    for pairs in (train, held):
        print('ranks', *(ranks(jacobian(pairs, p)) for p in POWERS))
    print('No calibration or within-scan bound established.')


if __name__ == '__main__':
    inspect(sys.stdin.buffer.read(1200001))
