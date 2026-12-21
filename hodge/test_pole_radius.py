"""Check the ideal uncertainty arc separately from the byte experiment."""
from math import pi,sin,cos
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from pole_radius import draw,errors,points

HERE = Path(__file__).resolve().parent


def run():
    rng = np.random.default_rng(40)
    for b in (3/128,.25,pi/3,1.55):
        extreme = np.array([[0.,0.,1.],[-sin(b),0.,cos(b)]])
        chord = extreme.mean(axis=0)
        unit = chord/np.linalg.norm(chord)
        candidates = np.vstack((extreme,chord,unit))
        np.testing.assert_allclose(candidates[:,[0,2]],points(b),rtol=0,atol=2e-15)
        theta = np.linspace(0,b,1001)
        true = np.stack((-np.sin(theta),np.zeros_like(theta),np.cos(theta)),axis=1)
        d = np.linalg.norm(true[:,None,:]-candidates,axis=2)
        np.testing.assert_allclose(d,[errors(b,t) for t in theta],rtol=0,atol=2e-15)
        bounds = [2*sin(b/2)]*2+[sin(b/2),2*sin(b/4)]
        np.testing.assert_allclose(d.max(axis=0),bounds,rtol=0,atol=2e-15)
        assert d[500,3]<1e-15 and abs(d[500,2]-(1-cos(b/2)))<1e-15
        for restricted in (False,True):
            probes = rng.normal(size=(500,3))
            if restricted:
                probes /= np.linalg.norm(probes,axis=1,keepdims=True)
            worst = np.linalg.norm(probes[:,None,:]-extreme,axis=2).max(axis=1)
            assert min(worst)>=bounds[2+int(restricted)]-1e-15
    svg = (HERE/'pole_radius.svg').read_text()
    assert svg==draw()+'\n'
    root = ET.fromstring(svg)
    assert len(root.findall('.//{*}circle'))==4
    curves = root.findall('.//{*}polyline')[-4:]
    for i,curve in enumerate(curves):
        xy = [list(map(float,pair.split(','))) for pair in curve.attrib['points'].split()]
        expected = [(630+460*j/200,472-260*errors(pi/3,pi*j/600)[i]) for j in range(201)]
        np.testing.assert_allclose(xy,expected,atol=.00051,rtol=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS four arcs, 4004 angles, 4000 candidate estimates and four curves')
