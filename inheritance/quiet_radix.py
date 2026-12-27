"""Exact worst-case fixed-length sizes for blocks of state symbols."""
from quiet_codec import quotient


def width(n,m):
    return (n**m-1).bit_length()


def encode(values,n):
    index = 0
    for v in values:
        if not 0<=v<n:
            raise ValueError('out of alphabet')
        index = index*n+v
    return index


def decode(index,n,m):
    if index<0:
        raise ValueError('negative index')
    digits = []
    for _ in range(m):
        index,x = divmod(index,n)
        digits.append(x)
    if index:
        raise ValueError('large index')
    return digits[::-1]


def report(check=None):
    for b in (3,12):
        states,k,data = quotient(b)
        t = len(data)
        full = t+len(states)*((k.bit_length()+7)//8)
        for m in (4096,65536):
            for block in (1,8,64,m):
                a,c = [width(n,block)*(m//block) for n in (len(states),k)]
                if check:
                    check(b,m,block,a,c)
                raw,small = (a+7)//8,(c+7)//8
                print(b,m,block,raw,small+t,small+full,raw-small-t,raw-small-full)
                if block==m:
                    print('bits',a,c,a-c)


if __name__=='__main__':
    report()
