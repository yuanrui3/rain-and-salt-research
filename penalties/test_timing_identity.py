"""Controls for the quantifier order and keyed comparison."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import timing_identity as t
from timing_decimal import D, envelope


def controls():
    zero,two,three = D(0),D('2e-9'),D('3e-9')
    assert envelope([(two,zero,two),(two,two,zero)])==(False,False,False)
    assert envelope([(two,zero,three),(two,three,zero)])==(False,True,True)
    assert envelope([(two,two,two)])==(True,True,False)
    assert envelope([(zero,two,two)])==(False,False,False)
    e = t.m.EPS
    a = (2*e,2*e)
    def cell(b=a,c=a,drift=True):
        return ((a,b,c),drift)
    ok = cell()
    assert t.combine([ok]*4)==(True,False,False,True,True,True)
    left,right = (2*e,0*e),(0*e,2*e)
    assert t.combine([cell(left),cell(right),ok,ok])==(False,False,False,False,True,True)
    both = cell((3*e,0*e),(0*e,3*e))
    assert t.combine([both]*4)==(False,True,True,True,True,True)
    assert t.combine([both,ok,ok,cell(drift=False)])==(False,False,True,False,False,True)
    keys = ((0,b'a',b'b'),(1,b'a',b'c'))
    rows = [(keys[0],ok),(keys[1],both)]
    tables = dict.fromkeys(t.CONFIGS,rows)
    assert list(t.align(keys,tables))==[(ok,)*4,(both,)*4]
    for changed in (rows[::-1],rows[:1],rows[:1]*2,rows+rows):
        try:
            t.align(keys,{**tables,t.CONFIGS[-1]:changed})
        except ValueError:
            continue
        raise AssertionError('bad alignment accepted')
    repeated = (keys[0],(1,b'a',b'b'))
    try:
        t.align(repeated,dict.fromkeys(t.CONFIGS,list(zip(repeated,[ok,both]))))
    except ValueError:
        return
    raise AssertionError('duplicate content accepted')


def verify():
    controls()
    output = StringIO()
    with redirect_stdout(output):
        t.report()
    pairs = [line.split() for line in output.getvalue().splitlines()]
    assert tuple(k for k,v in pairs)==t.LABELS
    values = [int(v) for k,v in pairs]
    assert values==[1,1,1,5,5,6]
    article = Path(__file__).with_name('TimingIdentity.md').read_text()
    labels = ('Every weight in all four configurations','Interior only in all four',
              'Interior only in at least one','One weight works in all four',
              'Each configuration admits a weight of its own',
              'At least one configuration admits some weight')
    for label,v in zip(labels,values,strict=True):
        assert article.count(f'| {label} | {v} |')==1
    print(output.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
