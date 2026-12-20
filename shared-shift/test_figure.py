"""Decode plot paths and check their spatial meaning on invented fields."""
import re
from xml.etree.ElementTree import fromstring

import numpy as np

from figure import COLOURS, SETS, figure
from study import joint, reference
from test_study import fixture


def decode(text, offsets=((82,174),(436,174),(790,174))):
    root = fromstring(text)
    ns = '{http://www.w3.org/2000/svg}'
    plots = [g for g in root.findall(ns+'g') if g.get('shape-rendering') == 'crispEdges']
    assert len(plots) == len(offsets)
    arrays = []
    for g,(left,top) in zip(plots,offsets,strict=True):
        assert g.get('transform') == f'translate({left},{top}) scale(0.5625)'
        image = np.full((512,512),-1,dtype=np.int8)
        for node in g.findall(ns+'path'):
            colour = COLOURS.index(node.get('fill'))
            runs = node.get('d')
            tokens = re.findall(r'M(\d+) (\d+)h(\d+)v(\d+)h-(\d+)Z', runs)
            assert ''.join(f'M{x} {y}h{w}v{h}h-{back}Z' for x,y,w,h,back in tokens) == runs
            for token in tokens:
                x,y,w,h,back = map(int, token)
                assert back == w and w > 0 and h > 0 and x+w <= 512 and y+h <= 512
                cells = image[y:y+h,x:x+w]
                assert (cells == -1).all()
                cells[:] = colour
        assert (image >= 0).all()
        arrays.append(image)
    return arrays


def analytic():
    # Pixel centres on an increasing horizontal and decreasing vertical axis.
    # Dyadic thresholds fall on grid lines so no cell straddles a boundary.
    x,y = np.meshgrid(np.arange(512)+.5-256, 256-np.arange(512)-.5)
    masks = [x>0,y>0,x<128,y< -128]
    data,rows = fixture()
    code = figure(joint(data,reference('\n'.join(rows))))
    for axes,image in zip(SETS,decode(code),strict=True):
        votes = sum(masks[i].astype(int) for i in axes)
        np.testing.assert_array_equal(image,np.where(votes==len(axes),1,np.where(votes==0,0,2)))
    for bad in (code.replace('scale(0.5625)','scale(1)',1),
                code.replace('M0 0h','M1 0h',1)):
        assert bad != code
        try:
            decode(bad)
        except AssertionError:
            continue
        raise AssertionError('accepted shifted panel')


def diagonal():
    line = {(x,y):x-y for x in (-1,0,1) for y in (-1,0,1)}
    tie = {p:0 for p in line}
    first,second,both = decode(figure([line,line,tie,line]))
    x,y = np.meshgrid(np.arange(512),np.arange(511,-1,-1))
    # Strict signs on interiors. The diagonal cuts exactly 512 cells.
    np.testing.assert_array_equal(first,np.where(x==y,3,np.where(x>y,1,0)))
    assert (second == 4).all() and (both == 4).all()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    analytic()
    diagonal()
    print('PASS all SVG cells, two synthetic maps and two rejected faults')
