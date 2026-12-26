"""Count by increasing frost thresholds. Audit the stream using byte operations."""
from itertools import accumulate
from random import Random
from joint_blocks import Block

D = 2**48
B = 8*D


def coverage(i):
    u,v = min(4*i,5*D),5*D
    return (510*u*u*(3*v-2*u)+v**3)//(2*v**3)


def counts(bits):
    n = 2**bits-1
    added = [0]*256
    added[0] = 1
    for k in range(1,(17*n+10)//20+1):
        lo,hi = 0,B//5
        rhs = (20*k-10)*B**3
        while hi-lo>1:
            m = (hi+lo)//2
            u = 5*m
            if 17*n*u*u*(3*B-2*u)>=rhs:
                hi = m
            else:
                lo = m
        assert 17*n*(5*lo)**2*(3*B-10*lo)<rhs<=17*n*(5*hi)**2*(3*B-10*hi)
        assert coverage(lo)==coverage(hi)
        added[coverage(hi)] += 1
    return list(accumulate(added))


def by_bytes(c,pairs):
    digits = [0]*c.size(len(pairs))
    for j,k in pairs:
        carry = c.starts[j]+k
        for i in range(len(digits)-1,-1,-1):
            carry,digits[i] = divmod(digits[i]*c.radix+carry,256)
        assert not carry
    return bytes(digits)


def rejects(method,*args):
    try:
        method(*args)
    except ValueError:
        return
    raise AssertionError('Invalid argument accepted')


rng = Random(1883)
for bits,expected in [(8,20289),(16,5149415)]:
    c = Block(bits)
    assert c.radix==expected
    widths = counts(bits)
    assert widths==[b-a for a,b in zip(c.starts,c.starts[1:])]
    for j,w in enumerate(widths):
        rejects(c.encode,[(j,w)])
        for k in (0,w-1):
            assert c.decode(c.encode([(j,k)]),1)==((j,k),)
    for n in range(1,6):
        size = c.size(n)
        assert size==n*(1+bits//8)-int(n==5)
        assert 256**(size-1)<expected**n<=256**size
        rejects(c.decode,(expected**n).to_bytes(size,'big'),n)
        rejects(c.decode,bytes(size+1),n)
        rejects(c.decode,bytes(size-1),n)
        for pairs in [((0,0),)*n,((255,widths[-1]-1),)*n]+[
                tuple((j,rng.randrange(widths[j])) for j in rng.choices(range(256),k=n))
                for _ in range(1000)]:
            block = c.encode(pairs)
            assert block==by_bytes(c,pairs) and c.decode(block,n)==pairs
    rejects(c.encode,[])
    rejects(c.encode,[(0,0)]*6)
    print(bits,expected,'codes, five records occupy',c.size(5),'bytes')
