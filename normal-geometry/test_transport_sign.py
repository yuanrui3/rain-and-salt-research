"""Symmetric rotations cancel signed corrections, but not their allowances."""
from decimal import Decimal as D
from math import pi,asin
from pathlib import Path
import numpy as np
from geometry import distances,reduce_sites


def test_angles():
    # Wet and dry endpoints lie at signed half-openings about a meridian.
    for cosine in (.8,.9,.99):
        theta = np.arccos(cosine)
        half = pi/6
        small = asin(.25)
        angles = np.array([[half,-half,theta+half,theta-half],
                           [half,-half,theta-half,theta+half],
                           [0.,0.,small,-small],[0.,0.,0.,0.]])
        a = np.tile(angles.T,(164,1,4))
        field = np.stack((np.sin(a),np.zeros_like(a),np.cos(a)),axis=-1)
        # C is zero for a common rotation. Reversing wet and dry gives
        # transported chord length 2 and transported arc length 2*pi/3.
        delta = 2*(1-cosine)
        expected = np.array([[delta,0,0,0,8*delta/3],
                             [4-delta,4,(2*pi/3)**2,4-2*delta,16/3],
                             [.25,.25,4*small**2,.25,4/15],
                             [0,0,0,0,0]])
        for rotation in (False,True):
            scores = distances(field,rotation)
            np.testing.assert_allclose(scores[0,:4]**2,expected,rtol=0,atol=1e-12)
            for omit in (False,True):
                np.testing.assert_allclose(reduce_sites(scores,omit)**2,
                                           expected.mean(axis=0),rtol=0,atol=1e-12)
        if cosine==.8:
            wrong = (4-2*delta)/.75
            assert wrong<expected[1,2]<expected[1,4]


def check_table(folder):
    rows = [s.split() for s in (folder/'results.txt').read_text().splitlines()
            if s.startswith(('direct ','rotation '))]
    table = [s.split('|')[1:-1] for s in (folder/'Results.md').read_text().splitlines()
             if s.startswith(('| Eight-bit |','| Continuous |'))]
    assert len(table)==4
    for path in ('direct','rotation'):
        for row in table:
            name,scored,*cells = [s.strip() for s in row]
            key = [path,'all' if scored=='All' else 'omit30',
                   'byte' if name=='Eight-bit' else 'continuous']
            d = {v[3]:list(map(D,v[4:])) for v in rows if v[:3]==key and v[3] in ('main','both')}
            x,y = d['main'],d['both']
            shifts = [b-a for a,b in zip(x[:3],y[:3],strict=True)]
            gap = y[3]-x[4] if shifts[2]>0 else y[4]-x[3]
            assert gap*shifts[2]>0 and abs(gap)>D('1e-12')
            assert [f'{v*10**6:+.5f}' for v in shifts+[gap]]==[s.replace('−','-') for s in cells]


if __name__=='__main__':
    test_angles()
    check_table(Path(__file__).resolve().parent)
    print('Transport sign, zero contrasts, both reductions and printed rankings passed')
