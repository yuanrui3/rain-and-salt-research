"""Enumerate raw codes, recover each late pattern and evaluate both cells."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import numpy as np
import quiet_spacing as a
import quiet_run as run


def shifts():
    for k,reported in enumerate(a.displacements(),1):
        nums = [sum(d*3**(k-1-i)*4**i for i,d in enumerate(word))
                for word in product((-1,1),repeat=k)]
        assert all(v%2 for v in nums)
        assert min(map(abs,nums))==reported
        if k<=3:
            n = a.bound(k)
            assert 2*3**(n+k)<=4**n and 2*3**(n+k-1)>4**(n-1)
    assert 2*3**14<=5*4**11


def brute():
    words = np.arange(2**17,dtype=np.int64)
    x = np.full_like(words,108)
    y = np.full_like(words,109)
    den = 1
    history = np.ones_like(words)
    for i in range(17):
        target = 108+((words>>i)&1)
        x,y,den = 3*x+target*den,3*y+target*den,4*den
        low = (2*x+den)//(2*den)
        high = (2*y+den)//(2*den)
        history = 2*history+high-low
    masks = {int(format(int(v),'018b')[::-1],2) for v in np.unique(history)}
    assert masks==a.histories()
    for start in range(15):
        actual = max(sum((v>>i)&1 for i in range(start,start+4)) for v in masks)
        assert actual==[4,4,4,4,4,3,3,2,2,2,2,1,1,1,1][start]
    for n in range(11,40):
        assert run.possible(n)
    late = np.unique(history&15,return_index=True)
    assert set(late[0])=={0,1,2,4,8}
    return words[late[1]]


def direct(words):
    for word in [*map(int,words),None]:
        x,y,den = 108,109,1
        codes = []
        for i in range(17):
            goal = 217 if word is None else 216+2*((word>>i)&1)
            x,y,den = 6*x+goal*den,6*y+goal*den,8*den
            if i>=13:
                codes.extend((2*v+den)//(2*den) for v in (x,y))
        count = sum(codes[i]!=codes[i+1] for i in range(0,8,2))
        assert count==4 if word is None else count<=1
        s = a.fs.surface
        z = s.evaluate(np.tile(s.UV,(8,1)),np.repeat(np.array(codes)/255.,16),
                       100,np.ones(128),s.MODEL,'neural').reshape(4,2,16,4)
        means = z.mean(axis=0)
        d = means[0]-means[1]
        got = [np.linalg.norm(d[:,3])/4,np.linalg.norm(d[:,:3])/4]
        np.testing.assert_allclose(got,a.rms(count),atol=1e-13,rtol=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    shifts()
    direct(brute())
    out = StringIO()
    with redirect_stdout(out):
        a.report()
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietSpacing.md').read_text()
