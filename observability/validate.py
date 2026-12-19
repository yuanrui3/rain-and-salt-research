"""Preflight two fixed-state pinhole frames. No images or hidden simulator data."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

EPS = 1e-6
DIGESTS = ('build', 'geometry', 'history', 'state', 'mask', 'light', 'shader')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def number(x):
    require(type(x) in (int, float) and math.isfinite(x), 'nonfinite or invalid scalar')
    return x


def vector(v, n):
    require(type(v) is list and len(v) == n, 'invalid vector length')
    return tuple(number(x) for x in v)


def name(x):
    require(type(x) is str and x.strip(), 'missing identifier')
    return x


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def camera(view):
    c = view['camera']
    wh = vector(c['size'], 2)
    require(all(type(i) is int and i > 0 for i in wh), 'invalid image size')
    k = vector(c['intrinsics'], 4)
    require(min(k[:2]) > 0, 'nonpositive focal length')
    pos = vector(c['center_m'], 3)
    rows = c['world_to_camera']
    require(type(rows) is list and len(rows) == 3, 'invalid rotation')
    axes = [vector(row, 3) for row in rows]
    for i, a in enumerate(axes):
        for j, b in enumerate(axes):
            require(abs(dot(a, b)-int(i == j)) <= EPS, 'nonorthogonal camera')
    a, b, c = axes
    det = sum(a[i]*(b[i-2]*c[i-1]-b[i-1]*c[i-2]) for i in range(3))
    require(abs(det-1) <= EPS, 'reflected camera')
    return wh, k, pos, axes


def classify(point, cam, surface):
    (w,h), (fx,fy,cx,cy), origin, axes = cam
    xyz = vector(point['xyz_m'], 3)
    delta = [x-y for x,y in zip(xyz, origin)]
    x,y,z = (number(dot(row, delta)) for row in axes)
    hit = point['sample']
    if hit is not None:
        uv = vector(hit['pixel'], 2)
        depth = number(hit['depth_m'])
        require(depth > 0, 'invalid depth')
        obj = name(hit['surface'])
    if z <= 0:
        require(hit is None, 'sample behind camera')
        return 'behind'
    u,v = number(fx*x/z+cx), number(fy*y/z+cy)
    if not (0 <= u < w and 0 <= v < h):
        require(hit is None, 'sample out of frame')
        return 'outside'
    if hit is None:
        return 'missing_sample'
    require(math.dist(uv, (u,v)) <= EPS, 'pixel mismatch')
    if depth < z - EPS:
        return 'occluded'
    if obj != surface:
        return 'other_surface'
    if abs(depth-z) > EPS:
        return 'depth_mismatch'
    return 'supported' if point['film'] > 0 else 'zero_support'


def inspect(v):
    for key in DIGESTS:
        require(re.fullmatch('[0-9a-f]{64}', v[key]), 'invalid digest '+key)
    name(v['surface'])
    for key in ('time_s', 'stage_mm', 'exposure_ev'):
        number(v[key])
    require(v['exposure_locked'] is True, 'unlocked exposure')
    cam = camera(v)
    require(type(v['anchors']) is list, 'invalid anchors')
    points = {}
    for a in v['anchors']:
        key = name(a['id'])
        require(key not in points, 'duplicate anchor')
        number(a['heat_mm'])
        for channel in ('rime','film'):
            require(0 <= number(a[channel]) <= 1, 'invalid '+channel)
        points[key] = (a, classify(a, cam, v['surface']))
    return cam, points


def compare(packet):
    mode, left, right = packet['mode'], packet['left'], packet['right']
    require(mode in ('material','motion'), 'unknown comparison')
    a, p = inspect(left)
    b, q = inspect(right)
    for key in (*DIGESTS[:-1], 'time_s','stage_mm','exposure_ev','surface'):
        require(left[key] == right[key], 'changed '+key)
    require(a[:2] == b[:2], 'different calibration')
    require((a == b) == (mode == 'material'), 'wrong camera for comparison')
    require((left['shader'] == right['shader']) == (mode == 'motion'),
            'wrong shader for comparison')
    shared = p.keys() & q.keys()
    pairs = Counter()
    positive, leakage = [], []
    for key in sorted(shared):
        x, s = p[key]
        y, t = q[key]
        for field in ('xyz_m','heat_mm','rime','film'):
            require(x[field] == y[field], 'changed anchor '+field)
        pairs[s+' / '+t] += 1
        if s == t == 'supported':
            positive.append(key)
        if s == t == 'zero_support':
            leakage.append(key)
    return {'status':'usable' if positive else 'unobservable',
            'left':len(p), 'right':len(q), 'shared':len(shared),
            'left_only':len(p)-len(shared), 'right_only':len(q)-len(shared),
            'visibility':dict(pairs), 'eligible':positive, 'leakage_controls':leakage}


def validate(packet):
    try:
        return compare(packet)
    except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
        return {'status':'invalid', 'reason':str(exc)}


def unique(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs), 'duplicate JSON key')
    return fields


if __name__ == '__main__':
    try:
        doc = json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique)
        result = validate(doc)
    except (OSError, ValueError, IndexError) as exc:
        result = {'status':'invalid','reason':str(exc)}
    print(json.dumps(result, sort_keys=True))
    sys.exit({'usable':0,'unobservable':1,'invalid':2}[result['status']])
