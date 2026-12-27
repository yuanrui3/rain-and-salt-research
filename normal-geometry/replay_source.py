"""Cross parameter and input storage at one fixed storm weighting."""
from contextlib import redirect_stdout
from io import StringIO
from math import fsum
import numpy as np
from replay_balance import split,support,joint,verify,collect,encode,decode,gap
from replay_margin import components
from replay_cost import parameters,SHAPES


def render(data,width,rounded,alternate=False):
    packed = np.frombuffer(parameters(width),dtype='<f'+str(width)).astype(float)
    arrays = []
    for shape in SHAPES:
        n = int(np.prod(shape))
        arrays.append(packed[:n].reshape(shape))
        packed = packed[n:]
    assert not len(packed)
    fields = []
    for _,x,g in data:
        f = np.floor(8191*x+.5)/8191 if rounded else x
        features = np.broadcast_to(arrays[-1],(*f.shape,16,8))
        frost = np.broadcast_to((2*f-1)[...,None,None],(*f.shape,16,1))
        h = np.concatenate([features,frost],axis=-1)
        for k in (0,2,4):
            if alternate:
                h = np.einsum('...i,ij->...j',h,arrays[k],optimize=False)
            else:
                h = h@arrays[k]
            h += arrays[k+1]
            if k<4:
                h = np.tanh(h)
        a,b,c = np.moveaxis(h.clip(-1.5,1.5),-1,0)
        s = (f*g)[...,None]
        u,v = .14*s*a,.14*s*b
        z = 1/np.sqrt(1+u*u+v*v)
        fields.append(np.stack((u*z,v*z,z,.09+.42*s+.16*s*c),axis=-1))
    return fields


def main():
    rows = collect()
    from score import stages,alt
    with redirect_stdout(StringIO()):
        labels = stages.pairs.predictions()[0]
        np.testing.assert_array_equal(labels,alt.study.inputs()[1])
    groups = split(labels)
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    axes = (slice(3),slice(3,4))
    def normalized(fields):
        a = np.stack([verify(fields,j)[0] for j in axes])
        return a/a.sum(axis=1,keepdims=True)
    end = decode(encode(data,13,4),13,4)[0]
    h,u,_,_ = joint(*normalized(end),groups)
    r = (1/h+min(1/support(d,groups) for d in normalized(ref)))/2
    fixed = 1-r*u
    expected = [.224942359417,.521779607039,-.041403374092,-.270031767425]
    actual = [gap(x,fixed,j) for x in (ref,end) for j in axes]
    np.testing.assert_allclose(actual,expected,rtol=0,atol=1e-8)
    print('parameter_bytes frost_bits weight normal roughness')
    scores = {}
    for width in (8,4):
        for bits in (0,13):
            fields = render(data,width,bits)
            other = (decode(encode(data,13,width),13,width)[0] if bits else
                     ref if width==8 else render(data,4,False,True))
            np.testing.assert_allclose(fields,other,rtol=0,atol=1e-12)
            for name,w in [('equal',np.ones(164)),('fixed',fixed)]:
                gaps = np.array([gap(fields,w,j) for j in axes])
                signs = [np.sign(fsum(w*components(fields,j))) for j in axes]
                np.testing.assert_array_equal(np.sign(gaps),signs)
                scores[width,bits,name] = gaps
                print(width,bits,name,*(f'{x:.9f}' for x in gaps))
    for name in ('equal','fixed'):
        effect = (scores[4,13,name]-scores[4,0,name])-(scores[8,13,name]-scores[8,0,name])
        print('interaction',name,*(f'{x:.9f}' for x in effect))


if __name__=='__main__':
    main()
