"""Exact witnesses and payload corruption checks on replayed patch outputs."""
import numpy as np
from pathlib import Path
from test_patch_certificate import oracle
from fractions import Fraction as F
from patch_certificate import sources,T,save,classify
from patch_bits import encode,decode,witnesses


def reject(cells,msg):
    try:
        decode(cells,msg)
    except ValueError:
        return
    raise AssertionError('accepted malformed payload')


def run(root):
    rows=[]
    ref,net,table=sources(root)
    for label,values in [('Network',net),('Lookup',table)]:
        pairs=[(F(float(x)),F(float(y))) for x,y in zip(ref,values)]
        truth=[int(abs(x-y)>T) for x,y in pairs]
        for m in (255,65535):
            for exact in (False,True):
                stored,msg=encode(pairs,m,exact)
                # Rebuild every interval from the supplied values only.
                cells=[(save(a[0],0 if exact else m),save(b[0],m)) for a,b in stored]
                assert decode(cells,msg)==truth
                # Independently find missed decisions and pack their
                # original flags using integer geometry and NumPy.
                expected=[oracle(x,y,m,exact) for x,y in zip(ref,values)]
                index=[i for i,r in enumerate(expected) if r[5]]
                flags=[int(not expected[i][0]) for i in index]
                assert msg==np.packbits(flags,bitorder='little').tobytes()
                assert encode(zip(ref,values),m,exact)==(cells,msg)
                opposite=list(pairs)
                locations=[]
                unresolved=0
                for i,(a,b) in enumerate(cells):
                    if classify(a,b)[1]>=0:
                        continue
                    locations.append(i)
                    evidence=witnesses(a,b)
                    if evidence is None:
                        unresolved+=1
                        continue
                    opposite[i]=evidence[1-truth[i]]
                    for side,(x,y) in enumerate(evidence):
                        assert (abs(x-y)>T)==side
                        for v,(center,l,u) in [(x,a),(y,b)]:
                            if l==u:
                                assert v==center
                            else:
                                assert l<v<u and abs(v*m-center*m)<F(1,2)
                                assert (center*m).denominator==1
                assert locations==index
                twin,other=encode(opposite,m,exact)
                assert twin==cells
                assert other==np.packbits([1-t for t in flags],bitorder='little').tobytes()
                assert decode(cells,other)==[int(abs(x-y)>T) for x,y in opposite]
                n=len(locations)
                print(label,m,exact,n,len(msg),unresolved)
                assert not unresolved and n and len(msg)==(n+7)//8
                arm='Exact' if exact else 'Rounded'
                rows.append(f'| {label} | {m.bit_length()} | {arm} | {n} | {len(msg)} |')
                reject(cells,msg[:-1])
                reject(cells,msg+bytes(1))
                if n%8:
                    reject(cells,msg[:-1]+bytes([msg[-1]|128]))
                changed=decode(cells,bytes([msg[0]^1])+msg[1:])
                assert [j for j in range(len(changed)) if changed[j]!=truth[j]]==locations[:1]


    # A valid empty side message when every decision is certified.
    cells,buf=encode([(0,0),(1,0)],65535,False)
    assert not buf and decode(cells,buf)==[0,1]
    reject(cells,b'\x00')
    doc=Path(__file__).with_name('PatchBits.md').read_text()
    assert rows==[line for line in doc.splitlines() if line.startswith(('| Network |','| Lookup |'))]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(__file__).resolve().parents[1])
