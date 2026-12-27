"""Dense ranks for a sequence of independently chosen clipped doses."""
from marked_sequence import aggregate
from marked_dose_codec import tri,sq,search


def coefficients(n,k):
    if type(n)!=int or type(k)!=int or min(n,k)<0:
        raise ValueError('invalid cap or count')
    t,q = tri(n),sq(n)
    values = [(1,0)]
    for _ in range(k):
        a,b = values[-1]
        values.append((1+t*a+n*b,n+(q-t)*a+(t-n)*b))
    return values


def block(n,t,coef):
    if t==n+1:
        return 1
    a,b = coef
    return t*a+b


def before(u,t,coef):
    # Sum over positive-width predecessor indices 1 through u-1.
    a,b = coef
    m = u-1
    return a*sq(m)+(b+(t-1)*a)*tri(m)+(t-1)*b*m


def encode(n,chunks):
    if not chunks:
        raise ValueError('empty history')
    coef = coefficients(n,len(chunks)-1)
    for i,(start,w,c) in enumerate(chunks):
        if not (0<=w<=n and 0<=start<=n-w and 0<=c<=n-w):
            raise ValueError('bad ramp')
        t = n-w+1
        if not w:
            index = 0
        elif i==0:
            index = start
        else:
            index = before(u,t,coef[i-1])+index*(u+t-1)+start-floor+u-1
        assert 0<=index<block(n,t,coef[i])
        u,floor = t,c
    return before(t,1,coef[-1])+floor*block(n,t,coef[-1])+index


def decode(n,k,rank):
    coef = coefficients(n,k)
    if type(rank)!=int or not 0<=rank<before(n+1,1,coef[-1])+n+1:
        raise ValueError('invalid rank')
    t = search(rank,n+1,lambda j:before(j,1,coef[-1]))
    floor,index = divmod(rank-before(t,1,coef[-1]),block(n,t,coef[-1]))
    chunks = [(0,0,0)]*(k+1)
    for i in range(k,-1,-1):
        w = n+1-t
        if not w or not i:
            chunks[i] = (index,w,floor)
            break
        u = search(index,n+1,lambda j:before(j,t,coef[i-1]))
        index,r = divmod(index-before(u,t,coef[i-1]),u+t-1)
        shift = r+1-u
        chunks[i] = (max(shift,0),w,floor)
        floor,t = max(-shift,0),u
    return chunks


def query(chunks,x,doses):
    for (a,w,c),d in zip(chunks,[0,*doses],strict=True):
        x = c+min(w,max(0,x+d-a))
    return x


if __name__=='__main__':
    for n in (1,16,255,65535):
        for k in (0,1,2,8,64):
            bits = (sum(aggregate(n,k))-1).bit_length()
            print(n,k,bits,(bits+7)//8,(-bits)%8)
