"""Toy cases for position aggregation, sign ties, and deliberately corrupted reports."""
from io import StringIO
from contextlib import redirect_stdout
import numpy as np
from offset_scores import render,score,summarize,normals
from check_offsets import parse,TILES,rows


def run():
    f = np.array([[[0.,.2],[.4,.5]],[[.98,.6],[.5,1.]]])
    x = np.zeros((16,64,3))
    y = np.zeros((8,64,3))
    y[...,2] = 1.
    a,r = score(x,f,y)
    np.testing.assert_array_equal(a,0.)
    assert r==(0,0)
    assert not np.array_equal(normals(f,5,0,1),normals(f,5,1,0))
    s = np.zeros((2,16,8,3,3))
    s[:,:,:,0,:] = (.25,1.,0.)
    s[:,:,:,1,:] = (1.,0.,-4.)
    s[:,0,:3,1,:] = (.25,1.,0.)
    s[1,1:,:,1,:] = (.25,1.,0.)
    # Exactly seven supporting tiles but the pooled interaction vetoes.
    veto = s[0,1].copy()
    veto[0,1] = (1.,16.,12.)
    assert summarize(veto)[1]==(8,7,7,0)
    tie = s[0,1].copy()
    tie[:2,1] = (.25+1e-13,0.,-1.-4e-13)
    assert summarize(tie)[1]==(6,8,6,0)
    buf = StringIO()
    with redirect_stdout(buf):
        render(s,np.zeros((2,16,8,3,2),dtype=int))
    base = dict(zip(TILES,s[0,0,:,1]-s[0,0,:,0]))
    text = buf.getvalue()
    result = parse(text,base)
    assert result['sites','all','all'][0]==(8,8,8,1)
    assert result['blocks','all','all'][0]==(5,5,5,0)
    first,second = rows(result)
    from offset_figure import draw
    from xml.etree import ElementTree as ET
    figure = ET.fromstring(draw(result))
    tags = list(figure.iter('{http://www.w3.org/2000/svg}text'))
    assert [int(t.text) for t in tags if t.get('font-size')=='26']==[5]+[8]*15+[5]+[0]*15
    assert [t.text for t in tags if 'of 16 positions' in t.text]==[
        '15 of 16 positions met the full rule','0 of 16 positions met the full rule']
    assert '15/16' in first and '0/16' in second
    for before,after in [('sites 1 0 72814','sites 0 1 72814'),
                         ('5 5 5 0','5 5 5 1'),
                         ('range blocks','range sites'),
                         ('repairs blocks 0','repairs blocks -1'),
                         ('7.500000000000000e-01','0.5')]:
        assert before in text
        with np.testing.assert_raises((ValueError,AssertionError)):
            parse(text.replace(before,after,1),base)
    print('PASS score, pooling, tie, veto, offset order and five incorrect reports')


if __name__=='__main__':
    run()
