"""Exercise cancellation, alignment, strict thresholds and every table cell."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import rounding_terms as r


def controls():
    def sample(*v):
        field = np.zeros((1,4,1,len(v)))
        field[0,2,0] = v
        return field
    for c,b,wanted in [
            ((1,),(2,),[1,1,2,4]),
            ((1,),(0,),[1,1,-2,0]),
            ((1,0,0),(1,1,0),[1,1,0,2]),
            ((0,),(0,),[0,0,0,0])]:
        x,y = sample(*c),sample(*b)
        for method in (r.terms,r.independent):
            assert method(x,y).tolist()==[wanted]
    x,y = sample(0),sample(1e-6)
    a,b,d = r.check_pair([(x,x),(x,y)])
    assert 0<b[0,3]-a[0,3]<1.e-9 and d.tolist()==[[0,1,1]]
    a,b,d = r.check_pair([(x,x),(x,sample(1.e-10))])
    assert d.tolist()==[[0,0,0]]


def verify():
    controls()
    out = StringIO()
    with redirect_stdout(out):
        r.report()
    lines = out.getvalue().splitlines()
    paper = Path(__file__).with_name('RoundingTerms.md').read_text().splitlines()
    names = {'rough':'Roughness','normal':'Normal','joint':'Both'}
    def row(values):
        assert paper.count('| '+' | '.join(values)+' |')==1
    seen = set()
    for line in lines:
        kind,*values = line.split()
        if kind=='rms':
            name,*cells = values
            key = kind,name
            row([names[name],*cells])
        else:
            mode,source,name,*cells = values
            key = kind,mode,source,name
            if kind=='counts':
                n,k = map(int,cells)
                assert 0<=k<=n<=164
                row([names[name],*cells])
            else:
                assert kind=='terms' and cells[-1]=='H'
                row([mode.title(),names[name],*cells[:-1],'Higher'])
        assert key not in seen
        seen.add(key)
    assert len(seen)==22
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
