"""Check the original transfer, the gap diagnosis and the separate zero rule."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from itertools import product
import numpy as np
import frost_transfer as t
import frost_gap_audit as gap
import frost_zero as zero


def controls():
    k = zero.key
    assert k('zero',255,0,1)==k('zero',0,255,0)
    assert k('raw',255,1,1)!=k('raw',254,1,1)
    assert k('gate',255,1,1)==k('gate',254,1,1)
    assert k('both',255,1,1)!=k('both',255,2,1)
    assert t.enumerate_choices((1,0),[[1,1,0],[0,1,0]])==(False,True,True)
    for labels in product((-1,0,1),repeat=2):
        for a,b in product(range(1,8),repeat=2):
            options = np.array([[bool(u&(1<<i)) for i in range(3)] for u in (a,b)])
            kept = all(v[x+1] for v,x in zip(options,labels,strict=True))
            unique = options.sum()==2
            assert t.enumerate_choices(labels,options)==(kept and unique,not kept,not kept and not unique)


def verify():
    controls()
    root = Path(__file__).parent
    first = (root/'FrostTransfer.md').read_text().splitlines()
    second = (root/'FrostGapAudit.md').read_text().splitlines()
    def row(text,values):
        assert text.count('| '+' | '.join(map(str,values))+' |')==1
    stream = StringIO()
    with redirect_stdout(stream):
        t.report()
        gap.replay()
        zero.report()
    lines = stream.getvalue().splitlines()
    assert len(lines)==59 and lines[14]=='total 24 20 0'
    for b in range(9,16):
        audit,summary = lines[2*(b-9):2*(b-8)]
        tag,depth,n,excess,*rest = audit.split()
        assert tag=='audit' and int(depth)==b and int(n)==int(b==13)
        assert float(excess)==(6.791049097820835e-17 if b==13 else 0.)
        assert rest==['0']*4
        row(first,summary.split())
    assert lines[15:18]==['outside 1 6.791049097820835e-17',
                         'normal lower zero arms 1 shared 0','before 0.0 tie distance 1e-09']
    for start,precision in [(18,60),(20,100)]:
        assert lines[start].split()==[str(precision),'measured','stored','real']+['6.791049097821E-17']*3
        assert all(float(v)==0 for v in lines[start+1].split()[-2:])
    assert lines.count('miss 1 1 1 1 1 2 2')==1
    rows = {}
    for line in lines[22:]:
        if line.startswith('miss'):
            continue
        depth,rule,*values = line.split()
        data = list(map(int,values))
        assert data[2:4]==[0,0] and data[7:9]==[0,0]
        rows[int(depth),rule] = data
    assert len(rows)==36
    for b in range(8,17):
        a,z = rows[b,'raw'],rows[b,'zero']
        assert a==rows[b,'gate'] and z==rows[b,'both'] and a[-1]==z[-1]
        row(second,[b,z[0],a[1],z[1],z[4],z[5],a[6],z[6],z[-1]])
    print(stream.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
