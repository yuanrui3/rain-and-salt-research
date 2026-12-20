"""Illumination and integrated intensity controls for a common tangent plane."""
from itertools import product
from math import sin, cos, radians, exp, log, fsum
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'sensitivity'))
from design import inputs

ANGLES = [(t,0) for t in (-65,-43,-27,-8,15,25,37,50)]
ANGLES += [(18,90),(38,-90),(65,47),(43,160)]


def close(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=1e-12)


def scalar(x,y,z,r,theta,az):
    t,a = radians(theta),radians(az)
    side = fsum((x*cos(a),y*sin(a)))
    light = fsum((side*sin(t), z*cos(t)))
    half = fsum((side*sin(t/2), z*cos(t/2)))
    shine = exp((2*(1-r*r)/(r*r))*log(half)) if half>0 else 0.
    return max(0.,light)*(.3+.5*shine), light, half


def illuminate(fields):
    fields = np.asarray(fields,float)
    if fields.shape[-1]!=4 or not np.isfinite(fields).all():
        raise ValueError('expected finite normals and roughness')
    n,r = fields[...,:3],fields[...,3:]
    if not ((r>0)&(r<1)).all():
        raise ValueError('invalid roughness')
    close(np.linalg.norm(n,axis=-1),1.)
    lights,views = np.array(inputs('Full')[0]).transpose(1,0,2)
    h = lights+views
    h /= np.linalg.norm(h,axis=1,keepdims=True)
    incident = n @ lights.T
    lobes = n @ h.T
    intensity = np.maximum(incident,0.)*(.3+.5*np.maximum(lobes,0.)**(2/r**2-2))
    calc = np.array([[scalar(*site,*pair) for pair in ANGLES] for site in fields.reshape(-1,4)])
    expected = calc.reshape((*incident.shape,3))
    close(intensity,expected[...,0])
    counts = []
    for col,values in enumerate((incident,lobes),1):
        other = expected[...,col]
        close(values,other)
        if np.any((values<0)!=(other<0)):
            raise ArithmeticError(f'clipping sign disagreement, zeros {(values==0).sum()}, {(other==0).sum()}')
        counts.extend((int((values<0).sum()),int((values==0).sum())))
    return intensity,tuple(counts)


def integrated(image,mm):
    if mm not in (0,5):
        raise ValueError('invalid square width')
    weights = np.array([mm,80-2*mm,mm])/80
    return sum(weights[i]*weights[j]*image[i:15+i,j:11+j] for i,j in product(range(3),repeat=2))


def response(signal,mm):
    if signal.shape[:3]!=(2,17,13):
        raise ValueError('expected both branches of a 17 by 13 field')
    result = integrated(signal[1],mm)-integrated(signal[0],mm)
    change = signal[1]-signal[0]
    def side(axis,d):
        # Interpolation at signed quadrant centre displacement mm/40.
        return (1-mm/40)*axis[1:-1]+(mm/40)*axis[1+d:16+d]
    total = np.zeros_like(result,dtype=float)
    for x,y in product((-1,1),repeat=2):
        column = side(change,x)
        total += ((40-mm)*column[:,1:-1]+mm*column[:,1+y:12+y])/160
    close(total,result)
    close(integrated(change,mm),result)
    return result
