"""Signed depth after bounded past and future unit changes."""
from budget import count,require_int


def saturation(n,b):
    require_int(n,b)
    return min(n//2,(b+1)//3)


def terminal(n,b):
    require_int(n,b)
    return int(b>=n)+sum(min(r+1,2*(b-r+1)) for r in range(min(n,b+1)))


def unrestricted(n,b):
    require_int(n,b)
    return count(n,b)-min(n+1,2*max(0,b-n+1))+int(b>=n)


def classes(n,b,h):
    require_int(n,b,h)
    total=unrestricted(n,b)
    for r in range(2*h+1,min(n,b+1)):
        d=max(0,2*r-b)
        for s in range(r+1):
            # Remove the forbidden open interval (s-d,s+d).
            bad=max(0,min(r-h,s+d-1)-max(h,s-d+1)+1)
            inside=r-2*h+1-bad
            total-=max(0,inside-1)
    return total


if __name__=='__main__':
    for b in (0,1,8,9,10,16,17,33,50,255,510,4000):
        h=saturation(255,b)
        k=unrestricted(255,b)
        assert classes(255,b,0)==terminal(255,b)
        assert classes(255,b,h)==k
        if h:
            assert classes(255,b,h-1)<k
        print(b,terminal(255,b),classes(255,b,1),h,classes(255,b,h-1) if h else '-',k)
