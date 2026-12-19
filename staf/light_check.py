"""Offline geometry checks and optional aggregate-only lamp metadata replay."""
import hashlib
import io
import itertools
import math
import re
import sys
import zipfile
import numpy as np
from directory import DIGEST, inventory
from geometry import certify, report, unit, validate, smallest, EPS, RADII

IDS = (53,54,80,83,106,107)
NUM = r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?'


def parse(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or sum(x.startswith('center_of_projection') for x in lines) != 1:
        raise ValueError('ambiguous center')
    m = re.fullmatch(r'center_of_projection\s*\['+3*(r'\s*('+NUM+r')\s*;')+r'\s*\]',lines[0])
    if m is None:
        raise ValueError('unexpected center field')
    xyz = list(map(float,m.groups()))
    # Second parse by field delimiters, without a numerical regex.
    body = text.split('[',1)[1].split(']',1)[0]
    tokens = [part.strip() for part in body.split(';')]
    if len(tokens) != 4 or tokens[-1] or list(map(float,tokens[:3])) != xyz:
        raise ValueError('coordinate disagreement')
    if not all(math.isfinite(v) for v in xyz):
        raise ValueError('nonfinite center')
    return xyz


def source(data):
    if len(data) != 1260407 or hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('unexpected specification')
    assert inventory(data) == (641,13,12,0)
    points = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for key in IDS:
            info = z.getinfo(f'README/light-stv-dome-coord/light_{key:03d}.stv')
            if not 0 < info.file_size < 4096:
                raise ValueError('invalid record size')
            points.append(parse(z.read(info).decode('ascii')))
    return np.asarray(points)


def rejects(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def tests():
    text = 'center_of_projection [ .25; -1; 1.5e2; ]\r\n'
    assert parse(text) == [.25,-1,150.]
    for invalid in ('',text*2,text.replace('-1','NaN'),text.replace('.25','1e999'),
                    text.replace('1.5e2;',''),text.replace(']', '2;]')):
        rejects(parse,invalid)
    rejects(source,b'')
    points = np.array([[1.,1.,1.], [2,-1,0], [-.5,1,2], [-1,2,-2], [0,-1,1]])
    for bad in (points[0], [0,0,0], [np.inf,1,0]):
        case = points.copy()
        case[-1] = bad
        rejects(validate,case)
    a,s,bounds = certify(points)
    assert min(a,s,bounds.min()) > EPS
    rotation = np.array([[.6,.8,0],[-.8,.6,0],[0,0,1]])
    for p in (points[::-1],points@rotation,points*1e-5,points*1e5):
        aa,ss,bb = certify(p)
        np.testing.assert_allclose([a,s],[aa,ss],rtol=0,atol=1e-12)
        np.testing.assert_allclose(bounds,bb,rtol=0,atol=1e-12)
    site = np.array([.37,.15,.18])
    shift = np.array([30.,-4.,11.])
    np.testing.assert_allclose(unit(points-site),unit((points+shift)-(site+shift)),rtol=0,atol=1e-12)
    for height in (0.,.6):
        angles = np.arange(5)*math.tau/5
        ring = np.column_stack((np.cos(angles), np.sin(angles), np.full(5,height)))
        aa,ss,bb = certify(ring)
        assert aa<EPS and ss<EPS and np.max(bb)<EPS
        if height:
            # Tilt the view to cancel the constant z component of the lights.
            view = unit(np.array([0.,1.,-height]))
            assert smallest(unit(ring)) > EPS and smallest(unit(unit(ring)+view)) < EPS
    rejects(unit,unit(points)-unit(points)[0])
    grid = unit(np.array([v for v in itertools.product((-1.,0.,1.),repeat=3) if any(v)]))
    radius = np.linalg.norm(points,axis=1).min()
    count = 0
    for e,(raw,half) in zip(RADII,bounds,strict=True):
        for position in ([np.zeros(3)] if e==0 else e*radius*grid):
            lights = unit(points-position)
            assert smallest(lights)+1e-12 >= raw
            almost = unit(-lights+np.array([1e-6,0.,0.]))
            for v in np.vstack((grid,almost)):
                if np.linalg.norm(lights+v,axis=1).min()<1e-14:
                    continue
                assert smallest(unit(lights+v))+1e-12 >= half
                count += 1
    print('PASS parsing, invalid inputs, invariance, degeneracy and',count,'defined view checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
    if sys.argv[1:] == ['--source']:
        report(IDS,source(sys.stdin.buffer.read(1800001)))
    elif sys.argv[1:]:
        raise SystemExit('use --source with the original specification on stdin')
