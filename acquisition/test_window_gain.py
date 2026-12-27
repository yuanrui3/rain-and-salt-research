"""Corner check using scalar shading and bisection of byte transitions."""
from itertools import product
import numpy as np
import window_check
import window_gain


def oracle(k,mode,fields):
    cuts = sorted({-120.,0.,*(t for t,_,_ in window_check.boundaries(k))})
    def sample(t):
        return np.array([window_check.scalar_row(window_check.packed(k,i,t)/255,mode)
                         for i in range(4)])
    short,long = [window_check.clip(sample,h,cuts) for h in (90,120)]
    truth = np.array([window_check.scalar_row(.85*window_check.state(k,i,0)[1],mode)
                      for i in range(4)])
    np.testing.assert_allclose([short,long,truth],fields,atol=1e-10,rtol=0)

    def direct(kind,group,e):
        changes = []
        for gains in product((1-e,1+e),repeat=4):
            a,b,c,d = gains
            if not dict(common=a==b==c==d,history=a==c and b==d,
                        schedule=a==b and c==d,row=True)[group]:
                continue
            ref = truth*np.asarray(gains)[:,None]
            def loss(im):
                x,y,z,w = im-ref
                if kind=='interaction':
                    return np.sum(((z-w)-(x-y))**2)/64
                return sum(np.dot(r,r) for r in (x,y,z,w))/256
            changes.append(loss(long)-loss(short))
        return min(changes),max(changes)
    return direct


def check_tables():
    from contextlib import redirect_stdout
    from io import StringIO
    from pathlib import Path
    buf = StringIO()
    with redirect_stdout(buf):
        window_gain.run(oracle)
    text = Path(__file__).with_name('WindowGain.md').read_text()
    rows = [[x.strip() for x in line.replace('−','-').strip('|').split('|')[1:]]
            for line in text.splitlines() if line.startswith('| ') and
            not line.startswith(('| Score','| Grouping'))]
    assert len(rows)==9
    counts = {}
    for line in buf.getvalue().splitlines():
        mode,kind,group,*rest = line.split()
        if kind=='10':
            col = ('reference','neural').index(mode)
            row = 5+list(window_gain.GROUPS).index(group)
            assert rows[row][col]==' to '.join(f'{float(x)*1e9:.3f}' for x in rest)
        else:
            e,status,n = rest
            counts[mode,kind,group,float(e),status] = int(n)
    for mode in window_gain.MODES:
        for kind in window_gain.KINDS:
            for i,g in enumerate(window_gain.GROUPS):
                row = rows[i if kind=='interaction' else 4]
                for e,n in zip(window_gain.BUDGETS,row,strict=True):
                    key = (mode,kind,g,e)
                    for status,want in [('tie',1),('both',int(n)),('retain',11-int(n))]:
                        assert counts.pop(key+(status,),0)==want
    assert not counts
    print(buf.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_tables()
