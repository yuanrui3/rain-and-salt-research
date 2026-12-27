"""Independent normal derivative samples and exact set-membership controls."""
from decimal import Decimal as D,localcontext
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
import frost_signed as s
import frost_point as point


def controls():
    e = s.base.m.EPS
    starts = np.array([-e,e,-2*e,0,-2*e,-2*e,2*e])
    ends = np.array([-e,e,0,2*e,2*e,-2*e,2*e])
    assert s.possible(starts,ends).astype(int).tolist()==[
        [0,1,0],[0,1,0],[1,1,0],[0,1,1],[1,1,1],[1,0,0],[0,0,1]]
    assert s.mul((-3,2),(-2,4))==(-12,8)
    assert s.mul((-3,2),(0,0))==(0,0)
    _,rate = s.loc.clip((np.array([-4.,2.]),np.array([-2.,3.])),
                        (np.array([-2.,-3.]),np.array([2.,3.])))
    assert not any(x.any() for x in rate)
    vals = np.array([[0.,0.,1.]])
    dv = np.array([[1.,-2.,0.]])
    for v in s.normal((vals,vals),(dv,dv)):
        assert np.array_equal(v,dv)
    original = np.ones((3,2),int)
    predicted = np.array([[1,1],[0,1],[-1,1]])
    actual = np.array([[1,0],[1,1],[0,1]])
    assert point.compare(original,predicted,actual).astype(int).tolist()==[
        [1,0,0,1,1],[0,1,1,0,1],[0,0,1,0,1]]
    assert np.array_equal(point.normalize(vals,dv),dv)
    f = np.array([[0.,.25,.5,.75]])
    net = {key:np.zeros_like(value) for key,value in s.loc.M.S.MODEL.items()}
    linear,hits = point.tangent(f,np.ones_like(f),net)
    assert hits==0 and not linear[...,:3].any()
    np.testing.assert_array_equal(linear[...,3],.42)
    np.testing.assert_allclose(.09+.42*f+.125*linear[:,:,0,3],.09+.42*(f+.125))
    field = np.arange(256.).reshape(1,4,16,4)
    lo,hi = s.predict_arm(f,f,np.ones_like(f),field)
    assert np.array_equal(lo,hi)


def shade(features,f,g,net):
    x = features+[2*f-1]
    for i in (1,2,3):
        x = [bias+sum(a*b for a,b in zip(x,weights,strict=True))
             for weights,bias in net[i]]
        if i<3:
            y = [(2*v).exp() for v in x]
            x = [(v-1)/(v+1) for v in y]
    a,b,c = [max(D('-1.5'),min(D('1.5'),v)) for v in x]
    u,v = D(.14)*g*f*a,D(.14)*g*f*b
    length = (1+u*u+v*v).sqrt()
    return (u/length,v/length,1/length,D(.09)+g*f*(D(.42)+D(.16)*c))


def independent():
    raw,gates,_ = s.base.inputs()
    features = s.loc._features(s.loc.M.S.UV,np.zeros(16),100)[:,:8]
    net = s.loc.M.S.MODEL
    weights = {i:[([D(float(w)) for w in row],D(float(b)))
                  for row,b in zip(net[f'w{i}'].T,net[f'b{i}'],strict=True)]
               for i in (1,2,3)}
    selected = np.flatnonzero(gates.any(axis=1))[[0,-1]]
    count = 0
    with localcontext() as ctx:
        ctx.prec = 70
        h = D('1e-22')
        for x in raw:
            values = x[selected]
            gate = gates[selected]
            a,b = s.derivatives(values,values,gate,net)
            for i,j in np.ndindex(values.shape):
                f,g = D(float(values[i,j])),D(float(gate[i,j]))
                if g==0 or not h<f<1-h:
                    continue
                for site in (0,7,15):
                    uv = [D(float(v)) for v in features[site]]
                    l,r = [shade(uv,f+step,g,weights) for step in (-h,h)]
                    expected = [float((y-x)/(2*h)) for x,y in zip(l,r,strict=True)]
                    for row in (a,b):
                        np.testing.assert_allclose(row[i,j,site],expected,atol=2e-13,rtol=1e-12)
                    count += 1
    assert count>0
    return count


def verify():
    controls()
    count = independent()
    stream = StringIO()
    with redirect_stdout(stream):
        s.report()
    lines = stream.getvalue().splitlines()
    assert len(lines)==6
    for line in lines:
        cells = line.split()
        if cells[0]=='audit':
            assert all(float(v)==0 for v in cells[2:])
        else:
            bits,group,n,actual,failed,agree,unknown,control,lost = cells
            assert int(agree)+int(failed)+int(unknown)==int(n)
            assert int(failed)<=int(actual) and int(lost)==0
    assert count==48
    root = Path(__file__).parent
    def row(text,cells):
        assert text.count('| '+' | '.join(cells)+' |')==1
    article = (root/'FrostSigned.md').read_text().splitlines()
    for line in lines:
        if not line.startswith('audit'):
            b,k,*rest = line.split()
            row(article,[b,k.title(),*rest])
    point_out = StringIO()
    with redirect_stdout(point_out):
        point.report()
    report = (root/'FrostPoint.md').read_text().splitlines()
    entries = point_out.getvalue().splitlines()
    assert len(entries)==11 and entries[0]=='boundary 0 0'
    for line in entries[1:]:
        first,second,*rest = line.split()
        if first=='outside':
            assert rest==['0','0.0']
        elif first=='maximum':
            row(report,[second,*rest])
        else:
            row(report,[first,'Unresolved' if second=='unknown' else second.title(),*rest])
    print(stream.getvalue(),end='')
    print('derivatives',count)
    print(point_out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
