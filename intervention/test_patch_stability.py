"""Check both perturbation extremes by a second exact integer calculation."""
from patch_stability import run,sources,margins,E,F,Path
from itertools import product


def check(x,y,m):
    a,b=float(x).as_integer_ratio()
    c,d=float(y).as_integer_ratio()
    scale=max(4096,b,d)*10**10
    whole=scale*m
    t=whole//4096
    e=whole//10**10
    def code(z):
        q,r=divmod(z,scale)
        return q+int(2*r>scale or (2*r==scale and q%2))
    def test(i,j):
        u,v=code(i),code(j)
        low=max(0,scale*v-scale//2)
        high=min(whole,scale*v+scale//2)
        def classify(left,right):
            if max(high-left,right-low)<=t:
                return 0
            if left>high+t or right<low-t:
                return 1
            return -1
        return (u,v,abs(i-j)>t,abs(u-v)*scale>t,
                classify(max(0,scale*u-scale//2),min(whole,scale*u+scale//2)),
                abs(i-v*scale)>t,classify(i,i))
    bounds=lambda z:(max(0,z-e),min(whole,z+e))
    i,j=a*(whole//b),c*(whole//d)
    return test(i,j),{test(r,s) for r,s in product(bounds(i),bounds(j))}


def validate(root):
    fields=sources(root)
    for label,m,mins,counts in run(fields):
        varied=[]
        for idx,(x,y) in enumerate(zip(fields[0],fields[1 if label=='Network' else 2])):
            nominal,corner=check(x,y,m)
            if corner!={nominal}:
                varied.append((divmod(idx,16),nominal,sorted(corner)))
        print(label,m,counts,varied)
        # Only the identified lookup code may need a separate argument.
        split=(label=='Lookup' and m==65535)
        assert counts in ([(0,)*6,(0,0,1,0,0,0)] if split else [(0,)*6])
        if counts[2]:
            assert len(varied)==1 and varied[0][0]==(186,13)
        for pos,nominal,choices in varied:
            assert split and pos==(186,13)
            assert {c[1] for c in choices}=={30885,30886}
            assert {c[2:] for c in choices}=={nominal[2:]}
        if split:
            i=186*16+13
            x,y=F(float(fields[0][i])),F(float(fields[2][i]))
            # Every point in the perturbation box. This works even
            # on a platform that rounds to the other adjacent code.
            assert abs(x-F(30886,m))+E<F(1,2*m)
            assert abs(y-F(61771,2*m))+E<F(1,m)
            assert abs(x-y)+2*E<F(1,4096)
            for k in (30885,30886):
                assert F(abs(k-30886)+1,m)<F(1,4096)
                assert abs(x-F(k,m))+E+F(1,2*m)<F(1,4096)
    # Freeze the original illustrative pair separately from rerunning
    # floating-point constructors whose last digits could vary.
    r=float.fromhex('0x1.e297f0e016205p-2')
    y=float.fromhex('0x1.e297e298e2e80p-2')
    nominal,corner=check(r,y,65535)
    assert nominal[:2]==(30886,30886)
    assert {z[1] for z in corner}=={30885,30886}
    assert all(z[2:]==(False,False,0,False,0) for z in corner)
    assert F(582,10**13)<margins(F(r),F(y),65535)[2]<F(583,10**13)
    for m in (255,65535):
        assert margins(F(1,2),F(1,2),m)[1:3]==(0,0)
        nominal,corner=check(.5,.5,m)
        assert len(corner)==4 and nominal in corner


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
