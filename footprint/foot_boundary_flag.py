"""Losslessly represent equality flags given the paired codes and trusted film."""
from foot_boundary_refine import HERE,sha256,setup,encode,median

PLAN='a0d1dd33254f3998d3f7944c5b9f15b98e0b218d113f14310944a3d6749f9a2e'

def compact(base,payload):
    flags=payload[:166]
    if len(base)!=332 or len(flags)!=166 or any(b>1 for b in payload):
        raise ValueError('invalid record')
    required=[]
    for i,z in enumerate(flags):
        if base[2*i]==base[2*i+1]:
            required.append(z)
        elif z:
            raise ValueError('equal films with differing codes')
    prefix=bytes([1]) if all(required) else bytes([0,*required])
    return prefix+payload[166:]

def expand(base,bits):
    if len(base)!=332 or not bits or any(b>1 for b in bits):
        raise ValueError('invalid record')
    i=1
    flags=[]
    for x,y in zip(base[::2],base[1::2],strict=True):
        if x!=y:
            flags.append(0)
        elif bits[0]:
            flags.append(1)
        else:
            if i>=len(bits):
                raise ValueError('missing flag')
            flags.append(bits[i])
            i+=1
    return bytes(flags)+bits[i:]

def main():
    assert __debug__ and sha256((HERE/'BoundaryFlagPlan.md').read_bytes()).hexdigest()==PLAN
    costs=[]
    full=collisions=failed=0
    for seed in range(201):
        info=setup(seed)
        payload,steps,ok=encode(info,2)
        base=info[0].astype('uint8').tobytes()
        compacted=compact(base,payload)
        assert expand(base,compacted)==payload
        full+=compacted[0]
        failed+=not ok
        collisions+=sum(x==y and not z for x,y,z in zip(base[::2],base[1::2],payload[:166],strict=True))
        costs.append(len(compacted))
    print('single fallback collisions failed minimum median mean maximum phase100')
    print(full,len(costs)-full,collisions,failed,min(costs),median(costs),f'{sum(costs)/len(costs):.6f}',max(costs),costs[100])

if __name__=='__main__':
    main()
