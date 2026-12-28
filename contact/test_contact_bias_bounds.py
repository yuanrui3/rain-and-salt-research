"""Independent integer offset search and explicit feasible record construction."""
from itertools import product
from pathlib import Path
from contact_bias_bounds import bounds
from test_contact_read import rebuild

ROOT = Path(__file__).resolve().parent


def split(total,limit,shared):
    # Alternative limited, alternative ample, source limited, source ample.
    parts = []
    for sign in (1,-1,-1,1) if shared else (1,-1):
        amount = max(-limit,min(limit,total))
        parts.append(sign*amount)
        total -= amount
    assert total==0
    if not shared:
        parts.extend([0,0])
    assert all(abs(k)<=limit for k in parts)
    return tuple(parts)


def witness(source,alt,d,r,reset,shared):
    assert not any(source[:6]) and not any(alt[:6])
    biases = set()
    for t,(z,x) in enumerate(zip(source,alt,strict=True)):
        delta = 0 if reset and t<6 else d
        b = split(delta,10-r,shared)
        biases.add((reset and t>=6,b))
        noise = split(z-x-delta,r,shared)
        errors = [i+j for i,j in zip(b,noise,strict=True)]
        assert x+errors[0]-errors[1]==z+errors[2]-errors[3]
        if not shared:
            assert errors[2:]==[0,0]
    assert len(biases)==1+int(reset)


def enumerate_bounds(z,r,reset,shared):
    # Possible differential errors formed by direct subtraction of sensor errors.
    def options(radius):
        s = range(-radius,radius+1)
        contrast = {a-b for a,b in product(s,repeat=2)}
        other = contrast if shared else [0]
        return {a-b for a,b in product(contrast,other)}
    bias,noise = options(10-r),options(r)
    assert len(noise)==max(noise)-min(noise)+1
    choices = []
    for d in bias:
        if not reset and -d not in noise:
            continue
        nearest,farthest = [0]*6,[0]*6
        for value in z[6:]:
            lo = value-d-max(noise)
            hi = value-d-min(noise)
            nearest.append(min(hi,max(lo,0)))
            farthest.append(max([lo,hi],key=abs))
        for path in [nearest,farthest]:
            choices.append((max(map(abs,path)),path,d))
    out = []
    for peak,path,d in (min(choices),max(choices)):
        witness(z,path,d,r,reset,shared)
        out.append(peak)
    return tuple(out)


def check():
    labels,data = rebuild()
    lines = (ROOT/'contact-bias-bounds.txt').read_text().splitlines()[1:]
    table = {tuple(row[:4]):row[4:] for row in map(str.split,lines)}
    assert len(table)==len(lines)==484
    memo = {}
    for name,rows in data.items():
        channels = [tuple(v[j+2]-v[j] for v in rows) for j in (0,1)]
        for group,question,r in product(('channel','reset'),('given','shared'),range(11)):
            a,b = [],[]
            for z in channels:
                key = z,r,group=='reset',question=='shared'
                if key not in memo:
                    memo[key] = enumerate_bounds(*key)
                lo,hi = memo[key]
                a.append(lo)
                b.append(hi)
            lower,upper = max(a),max(b)
            status = 'ambiguous' if lower<=10<upper else 'above' if upper>10 else 'within'
            assert status=='ambiguous' or labels[name]['shift']==(status=='above')
            assert table.pop((name,question,group,str(r)))==[str(lower),str(upper),status]
    assert not table
    for low,high in [(-11,10),(-40,40),(0,10),(-10,0),(0,0),(21,41)]:
        z = [0]*6+[low,high]*3+[high]
        for g,q,r in product(('channel','reset'),('given','shared'),range(11)):
            assert bounds(z,r,g,q)==enumerate_bounds(z,r,g=='reset',q=='shared')
    assert bounds([0]*6+[10]*7,0,'channel','shared')==(10,10)
    assert bounds([0]*6+[10]*7,0,'reset','shared')==(0,50)


if __name__=='__main__':
    check()
