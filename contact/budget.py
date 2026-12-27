"""Shortest unit-step windows for clipped integer updates."""


def require_int(*values):
    if any(type(n) is not int or n<0 for n in values):
        raise ValueError('Expected nonnegative integers')


def cost(n,s,l,w):
    require_int(n,s,l,w)
    if max(s,l)+w>n or (not w and s):
        raise ValueError('Noncanonical transfer')
    if not w:
        return n+min(l,n-l)
    return 2*(n-w)-abs(s-l)


def path(n,s,l,w):
    cost(n,s,l,w)
    if not w:
        return [-1]*n+[1]*l if l<=n-l else [1]*n+[-1]*(n-l)
    r=n-w
    if s<=l:
        return [-1]*s+[1]*r+[-1]*(r-l)
    return [1]*(r-s)+[-1]*r+[1]*l


def count(n,b):
    require_int(n,b)
    # Constants near either endpoint.
    total=min(n+1,2*max(0,b-n+1))
    for r in range(min(n,b+1)):
        d=max(0,2*r-b)
        # Surviving pairs satisfy |s-l| >= d on a square of side r+1.
        total+=(r+1)**2 if not d else (r+1-d)*(r+2-d)
    return total


if __name__=='__main__':
    for b in (0,1,8,9,10,16,17,33,50,255,510,4000):
        k=count(255,b)
        print(b,k,(k-1).bit_length())
