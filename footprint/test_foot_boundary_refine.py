"""Independent stream reader. The stopping rule sees only codes, sites and bits."""
from contextlib import redirect_stdout
from io import StringIO
from test_foot_boundary import oracle,evaluate,NET
from foot_boundary_refine import setup,encode,HERE,main,np

def reject_if(bad):
    if bad:
        raise ValueError('Invalid refinement record')

def decode(base,shared,mode,bits):
    reject_if(len(base)!=332 or mode not in (0,1,2))
    n=0
    def read():
        nonlocal n
        reject_if(n>=len(bits) or bits[n] not in (0,1))
        n+=1
        return bits[n-1]
    zero=[bool(read()) if mode else False for _ in range(166)]
    reject_if(any(z and base[2*i]!=base[2*i+1] for i,z in enumerate(zero)))
    ranges=[(max(0,2*x-1)*256,min(510,2*x+1)*256) for x in base]
    for step in range(9):
        distances=[]
        for i,z in enumerate(zero):
            if z:
                distances.append((0,0))
                continue
            a,b=ranges[2*i:2*i+2]
            corners=[abs(x-y) for x in a for y in b]
            near=0 if a[0]<=b[1] and b[0]<=a[1] else min(corners)
            distances.append((near,max(corners)))
        low,high=zip(*distances)
        first=sum(high[:110])*56<sum(low[110:])*110
        second=sum(high[110:])<sum(low[j] for j in shared)
        if first and second or step==8:
            reject_if(n!=len(bits))
            return step,first and second,ranges
        for j,(lo,hi) in enumerate(ranges):
            i=j//2
            if zero[i] or (mode==2 and first and i<110 and i not in shared):
                continue
            assert (hi+lo)%2==0
            mid=(hi+lo)//2
            ranges[j]=(mid,hi) if read() else (lo,mid)

def bad(*args):
    try:
        decode(*args)
    except ValueError:
        return
    raise AssertionError('Malformed stream accepted')

def independent(t,seed):
    grid=[(x,y) for x in range(-8,9) for y in range(-6,7)]
    sites={k for k in grid if min(oracle(*k,t,True,f) for f in (0,1))>0}
    uv=[[(x+8.5)/17,(y+6.5)/13] for x,y in sorted(sites)]
    pairs=[[oracle(*pt,t,True,f)/32 for f in (0,1)] for pt in sorted(sites)]
    output=[evaluate(uv,values,seed,1.,NET)[:,3] for values in zip(*pairs)]
    return sites,[p==q for p,q in pairs],[float(x).as_integer_ratio() for pair in zip(*output) for x in pair]

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'foot-boundary-refine.txt').read_text()
for seed in range(201):
    old,x,early=independent(11,seed)
    new,y,late=independent(12,seed)
    ids={i for i,pt in enumerate(sorted(old)) if pt in new}
    assert new<old and len(ids)==56
    info=setup(seed)
    base=bytes(info[0].astype('uint8').tobytes())
    assert list(info[2])==x+y
    from fractions import Fraction
    assert list(base)==[round(Fraction(p*255,q)) for p,q in early+late]
    for mode in range(3):
        payload,n,ok=encode(info,mode)
        packed=np.packbits(np.frombuffer(payload,dtype=np.uint8))
        received=np.unpackbits(packed,count=len(payload)).tobytes()
        assert received==payload
        k,certified,ranges=decode(base,ids,mode,received)
        assert (n,ok)==(k,certified) and certified
        if mode==2:
            assert n in (2,3) and len(payload)==166+n*96
        for (p,q),(lo,hi) in zip(early+late,ranges,strict=True):
            assert lo*q<=p*510*256<=hi*q
        if seed==100:
            bad(base,ids,mode,payload[:-1])
            bad(base,ids,mode,payload+bytes([0]))
            if mode:
                i=next(i for i in range(166) if base[2*i]!=base[2*i+1])
                bad(base,ids,mode,payload[:i]+bytes([1])+payload[i+1:])

# All sites tied, including endpoints clipped at 0 and 1. No strict sign can hold.
for k in (0,1,254,255):
    for mode in range(3):
        lo=max(0,2*k-1)*256
        hi=min(510,2*k+1)*256
        tie=(lo+hi)//2
        values=np.full((166,2),k,dtype=int)
        same=np.zeros(166,dtype=bool)
        keep=np.array([i in ids or i>=110 for i in range(166)])
        bits,n,ok=encode((values,keep,same,np.full_like(values,tie)),mode)
        step,decision,intervals=decode(bytes([k])*332,ids,mode,bits)
        assert step==n==8 and not decision and not ok
        assert intervals==[(tie,tie+(hi-lo)//256)]*332
        assert bits[166 if mode else 0]==1
