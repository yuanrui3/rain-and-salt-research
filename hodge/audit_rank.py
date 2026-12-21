"""Independent coordinate loops, reader and linear forms for the placement study."""
from collections import defaultdict
from math import sqrt, fsum, isfinite
from pathlib import Path
from report import parse
from test_trace import fields
from test_edge_code import read
from trace import inputs
import edge_code as ec

HERE = Path(__file__).resolve().parent
PAIRS = (('Split','Direct'),('Split','Cosine'),('Cosine','Direct'))


def groups(side,incoming):
    result = defaultdict(list)
    present = set()
    for x in range(17):
        for y in range(13):
            for axis in range(2):
                if axis==0 and x!=(0 if incoming else 16):
                    i = (x-int(incoming))*13+y
                elif axis==1 and y!=(0 if incoming else 12):
                    i = 208+12*x+y-int(incoming)
                else:
                    continue
                assert i not in present
                present.add(i)
                result[axis,x//side,y//side].append(i)
    assert present==set(range(412))
    return list(result.values())


def independent(a,b,t,tiles):
    # Linear term for minimum, maximum, or fitting the field to itself separately.
    def cost(indices):
        v = sorted(t[i] for i in indices)
        u = sorted(a[i]-b[i] for i in indices)
        x = sorted(a[i] for i in indices)
        y = sorted(b[i] for i in indices)
        return (fsum(t[i]*(a[i]-b[i]) for i in indices),
                fsum(h*j for h,j in zip(v,u)),
                fsum(h*j for h,j in zip(v,reversed(u))),
                fsum(h*(p-q) for h,p,q in zip(v,x,y)))
    c = fsum((p-q)*(p+q) for p,q in zip(a,b))
    return [(c-2*fsum(col))/412 for col in zip(*(cost(indices) for indices in tiles))]


def classify(v):
    return 'tie' if abs(v)<=1e-15 else ('lower' if v<0 else 'higher')


def decisions(x,l,h,z):
    pair = (classify(l),classify(h))
    if pair[0] == pair[1]:
        verdict = pair[0]
    elif 'tie' in pair:
        verdict = 'one_sided'
    else:
        assert pair==('lower','higher')
        verdict = 'either'
    return [classify(x),verdict,classify(z)]


def load_results(text):
    head,*rows = text.strip().splitlines()
    assert head.split()==('seconds material edges side first second registered minimum '
                          'maximum separate order admissible separate_order').split()
    result = {}
    for row in rows:
        t,m,d,s,a,b,*data = row.split()
        key = (int(t),m,d,int(s),a,b)
        assert key not in result and len(data)==7
        x,l,h,z = map(float,data[:4])
        assert all(map(isfinite,(x,l,h,z))) and l<=h
        assert l-1e-17<=min(x,z) and max(x,z)<=h+1e-17
        assert decisions(x,l,h,z) == data[4:]
        result[key] = ([x,l,h,z],data[4:])
    assert len(result)==810
    return result


def check():
    archive = parse((HERE/'scores.txt').read_text())
    remaining = load_results((HERE/'rank.txt').read_text())
    for time,material,n in inputs():
        for incoming in (False,True):
            t,_ = fields(n,incoming)
            key = (time,material,'in' if incoming else 'out')
            _,old,prior = archive[key]
            decoded,err = {},{}
            for name in ('Direct','Cosine','Split'):
                raw = ec.encode(name,t)
                assert len(raw)==214
                decoded[name] = list(map(float,ec.basis(name) @ read(raw,name)))
                err[name] = sqrt(fsum((u-v)**2 for u,v in zip(decoded[name],t))/412)
                assert abs(err[name]-float(old[name][0]))<=5.01e-13
            for j,(a,b) in enumerate(PAIRS):
                gap = err[a]-err[b]
                decision = 'tie' if abs(gap)<=1e-12 else ('lower' if gap<0 else 'higher')
                prior_gap = old[a][0] - old[b][0]
                assert decision == ('tie' if prior_gap==0 else 'lower' if prior_gap<0 else 'higher')
                if j<2:
                    assert decision==prior[j+1]
                last = None
                for side in (1,2,4,8,17):
                    reported,classes = remaining.pop((*key,side,a,b))
                    calculated = independent(decoded[a],decoded[b],list(map(float,t)),groups(side,incoming))
                    assert max(abs(x-y) for x,y in zip(reported,calculated))<=1e-17
                    assert decisions(*calculated)==classes
                    x,lo,hi,z = reported
                    if side==1:
                        assert x==lo==hi==z
                    else:
                        assert lo<=last[0]+1e-17 and hi>=last[1]-1e-17
                    last = lo,hi
                    if time in (2,14,16):
                        assert not any(reported) and classes==['tie']*3
    assert not remaining
    print('PASS 810 intervals, 162 archived slope RMS values, nesting, ties and all decisions')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
