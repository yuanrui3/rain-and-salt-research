"""Fixed synthetic illumination. Only normal maps vary within a material."""
from itertools import product
from math import hypot
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'area-average'))
from signal_controls import illuminate, integrated, response

GROUPS = {'plane': tuple(range(8)), 'outside': tuple(range(8,12))}
TOL = 1e-12


def light(normal, roughness):
    if normal.shape != (2,221,3) or roughness.shape != (2,221):
        raise ValueError('expected paired fields')
    if np.any(normal[:,:,2] <= 0):
        raise ValueError('nonpositive normal')
    fields = np.concatenate((normal,roughness[:,:,None]), axis=-1)
    return illuminate(fields.reshape(2,17,13,4))


def sample(image, mm):
    if image.shape != (2,17,13,12) or not np.isfinite(image).all():
        raise ValueError('invalid intensity')
    out = np.stack([integrated(x,mm) for x in image])
    np.testing.assert_allclose(out[1]-out[0], response(image,mm), rtol=0, atol=TOL)
    return out


def scores(target, prediction, mm):
    ref = sample(target,mm)
    pred = sample(prediction,mm)
    errors = pred-ref
    arrays = [ref[1]-ref[0], errors, errors[1]-errors[0]]
    result = {}
    cols = [x.reshape(-1,12) for x in arrays]
    for key, ids in [*((str(i+1),(i,)) for i in range(12)), *GROUPS.items()]:
        result[key] = tuple(float(np.sqrt(np.mean(x[:,ids]**2))) for x in cols)
    return result


def audit(target, prediction, mm, measured):
    # Quadrature on four rectangles. Each restriction is bilinear.
    weight = mm/40
    def integrate(img):
        a = img[:,1:-1,1:-1,:]
        total = np.zeros_like(a)
        for dx,dy in product((-1,1), repeat=2):
            edge = img[:,1+dx:16+dx,1:-1,:]+img[:,1:-1,1+dy:12+dy,:]
            corner = img[:,1+dx:16+dx,1+dy:12+dy,:]
            total += ((1-weight)**2*a+weight*(1-weight)*edge+weight**2*corner)/4
        return total
    u,v = integrate(target),integrate(prediction)
    s = u[1]-u[0]
    d = (v[1]-v[0])-s
    assert set(measured) == {str(i+1) for i in range(12)} | set(GROUPS)
    for key, result in measured.items():
        ids = (int(key)-1,) if key.isdigit() else (range(8) if key=='plane' else range(8,12))
        ref = []
        for z in (s, v-u, d):
            col = z[...,ids].ravel()
            ref.append(hypot(*col)/np.sqrt(len(col)))
        np.testing.assert_allclose(result,ref,rtol=0,atol=1e-14)


def comparison(left, right):
    if not np.isfinite([left,right]).all():
        raise ValueError('invalid loss')
    return 'tie' if abs(left-right)<=TOL else 'win' if left<right else 'loss'
