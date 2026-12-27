"""Branch the sequence tree, then count paired hits by number of switches."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import quiet_moment as a
from quiet_spacing import fs

FAIR = ['407729/65536','131067/32768','131067/32768','210949/32768',
        '195489/32768','817207/131072','814051/131072','407145/65536']


def check(p,h,rows):
    s = 2**p
    x = np.array([[0,s]],dtype=np.int64)
    last = changes = np.zeros(1,dtype=int)
    symbols = []
    if p:
        trans = np.array([[round(F(3*i+g,4)) for i in range(s+1)] for g in (0,s)])
    for n in range(18):
        symbols.append(np.repeat(2*x>=s,2**(17-n),axis=0))
        if n==17:
            break
        bit = np.tile([0,1],len(x))
        changes = np.repeat(changes,2)+(bit!=np.repeat(last,2) if n else 0)
        last = bit
        x = np.repeat(x,2,axis=0)
        if p:
            x = trans[bit[:,None],x]
        else:
            x = 3*x+bit[:,None]*s
            s *= 4
    codes = np.stack(symbols,axis=1)
    hit = (codes[:,:,0]!=codes[:,:,1]).astype(np.int64)
    blocks = []
    for j in range(17):
        group = hit[changes==j]
        assert len(group)==2*comb(16,j)
        blocks.append(group.T@group)
    for r,(marg,first,square,ind) in zip((1,4,7),rows):
        joint = sum(r**(16-j)*(8-r)**j*b for j,b in enumerate(blocks))
        assert [F(int(u),a.DEN) for u in joint.diagonal()]==marg
        assert F(int(joint.sum()),a.DEN)==square
        assert sum(v if i==j else v*w for i,v in enumerate(marg) for j,w in enumerate(marg))==ind
        if r==4:
            assert first==F(FAIR[(0,*a.BITS).index(p)])
    if p in (0,12):
        for count,i in zip(*np.unique(hit.sum(axis=1),return_index=True)):
            frost = (108+codes[i].astype(int)).ravel()/255.
            mat = fs.surface.material(frost,np.ones(36),'neural').reshape(18,2,16,4)
            d = mat[:,1].mean(axis=0)-mat[:,0].mean(axis=0)
            got = [np.linalg.norm(d[:,3])/4,np.linalg.norm(d[:,:3])/4]
            np.testing.assert_allclose(got,np.array(a.rms(4))*count/18,rtol=0,atol=1e-13)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    buf = StringIO()
    with redirect_stdout(buf):
        a.report(check)
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietMoment.md').read_text()
