"""Independent integer lattice and vertex check on the published outputs."""
from pathlib import Path
import patch_certificate as pc


def oracle(x,y,m,exact):
    a,b=float(x).as_integer_ratio()
    c,d=float(y).as_integer_ratio()
    unit=max(b,d,4096)
    size=unit*m
    tol=size//4096
    def interval(num,den,keep):
        v=num*(size//den)
        if keep:
            return v,v,v
        idx,r=divmod(v,unit)
        if r*2>unit or (r*2==unit and idx%2):
            idx+=1
        center=idx*unit
        left=max(0,center-unit//2)
        right=min(size,center+unit//2)
        assert left<=v<=right
        return center,left,right
    u,l,r=interval(a,b,exact)
    v,p,q=interval(c,d,False)
    vertices=[abs(z-w) for z in (l,r) for w in (p,q)]
    low=0 if max(l,p)<=min(r,q) else min(vertices)
    high=max(vertices)
    diff=abs(a*(size//b)-c*(size//d))
    assert low<=diff<=high
    ok=diff<=tol
    decoded=abs(u-v)<=tol
    pending=low<=tol<high
    return (ok,ok and not decoded,decoded and not ok,high<=tol,low>tol,pending,pending and ok,
            (high<=tol and not ok) or (low>tol and ok))


def validate(root):
    ref,network,table=pc.sources(root)
    expected=[]
    lookup_errors=[]
    for name,values in [('neural',network),('lookup',table)]:
        for m in (255,65535):
            for exact in (False,True):
                rows=[]
                for x,y in zip(ref,values):
                    r=oracle(x,y,m,exact)
                    assert r==pc.record(x,y,m,exact) and not r[-1]
                    rows.append(r)
                assert len(rows)==3488
                assert all(r==(True,False,False,m==65535,False,m==255,m==255,False) for r in rows[:16])
                totals=list(map(sum,zip(*rows)))
                assert totals[-1]==0
                cells=['Network' if name=='neural' else 'Lookup',m.bit_length(),
                        'Exact' if exact else 'Rounded',*totals[:-1]]
                expected.append('| '+' | '.join(map(str,cells))+' |')
                if name=='lookup' and m==255:
                    lookup_errors.append(totals[1]+totals[2])
                print(name,m,exact,*totals)
    text=Path(__file__).with_name('PatchDecision.md').read_text()
    assert [s for s in text.splitlines() if s.startswith('| ') and not s.startswith('| Method')]==expected
    assert lookup_errors==[159,2952] and '159 wrong' in text and '**2,952** wrong' in text
    for m in (255,65535):
        for x in (0,.5,1):
            for y in (0,.5,1,1/4096,1-1/4096):
                for exact in (True,False):
                    assert oracle(x,y,m,exact)==pc.record(x,y,m,exact)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
