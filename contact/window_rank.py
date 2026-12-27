"""Dense contact event summaries with a known time origin and length."""
from math import comb
from window_summary import Window


def integer(x,minimum=0):
    if type(x)!=int or x<minimum:
        raise ValueError('invalid integer')
    return x


def triangle(n):
    return n*(n+1)//2


def choices(d):
    return 1+(d-1)**2//4


def prefix(n,d):
    """Loaded classes with inclusive span at most d. Sum two quartics exactly."""
    total = 0
    for first in (1,2):
        steps = (d+2-first)//2
        values = [triangle(n+1-j)*choices(j) for j in range(first,first+10,2)]
        for order in range(1,6):
            total += comb(steps,order)*values[0]
            values = [b-a for a,b in zip(values,values[1:])]
    return total


def size(n):
    integer(n,1)
    return n+1+prefix(n,n)


def before_run(d,r):
    # One single run, then lengths d-2, d-4, ... for two, three, ... runs.
    return 0 if r==1 else 1+(r-2)*(d-r+1)


def last_at_most(limit,fn,x):
    lo,hi = 0,limit+1
    while lo+1<hi:
        mid = (lo+hi)//2
        if fn(mid)<=x:
            lo = mid
        else:
            hi = mid
    return lo


def rank(w):
    if not isinstance(w,Window):
        raise ValueError('expected Window')
    start = integer(w.start)
    n = integer(w.stop,start+1)-start
    c = integer(w.clear_from,start)-start
    m,r = integer(w.loaded),integer(w.runs)
    if c>n:
        raise ValueError('clear suffix outside window')
    if w.first is None:
        if w.last is not None or m or r:
            raise ValueError('inconsistent empty load')
        return c
    lead = integer(w.first,start)-start
    end = integer(w.last,w.first)+1-start
    d = end-lead
    if end>c or r<1 or (r==1 and m!=d) or not r<=m<=d-r+1:
        raise ValueError('impossible load span, suffix or run lengths')
    place = triangle(n-d+1)-triangle(n-d+1-lead)+c-end
    inner = before_run(d,r)+(m-r if r>1 else 0)
    return n+1+prefix(n,d-1)+place*choices(d)+inner


def decode(start,n,code):
    integer(start)
    if integer(code)>=size(n):
        raise ValueError('unused rank')
    if code<=n:
        return Window(start,start+n,None,None,0,0,start+code)
    x = code-n-1
    d = 1+last_at_most(n-1,lambda k:prefix(n,k),x)
    place,inner = divmod(x-prefix(n,d-1),choices(d))
    width = n-d+1
    def base(i):
        return triangle(width)-triangle(width-i)
    leading = last_at_most(width-1,base,place)
    a = start+leading
    c = a+d+place-base(leading)
    if not inner:
        m,r = d,1
    else:
        r = 1+last_at_most((d-1)//2,lambda k:before_run(d,k+1),inner)
        m = r+inner-before_run(d,r)
    return Window(start,start+n,a,a+d-1,m,r,c)


def write(w):
    value = rank(w)
    return value.to_bytes(((size(w.stop-w.start)-1).bit_length()+7)//8,'big')


def read(start,n,buf):
    if type(buf)!=bytes or len(buf)!=((size(n)-1).bit_length()+7)//8:
        raise ValueError('wrong record size')
    return decode(start,n,int.from_bytes(buf,'big'))


def load_patterns(w):
    """Distinct binary load sequences compatible with a summary."""
    rank(w)
    if w.runs<=1:
        return 1
    d = w.last-w.first+1
    return comb(w.loaded-1,w.runs-1)*comb(d-w.loaded-1,w.runs-2)


if __name__=='__main__':
    for n in (1,8,9,10,16,17,33,50,60,100,1000,4000,2**32):
        print(n,size(n),(size(n)-1).bit_length())
    w = Window(0,4000,554,1499,843,104,1507)
    print(rank(w),write(w).hex(),len(str(load_patterns(w))),(load_patterns(w)-1).bit_length())
