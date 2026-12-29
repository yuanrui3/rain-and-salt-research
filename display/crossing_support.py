"""Check the coverage of the four sampled history weights by strict inequalities."""
from fractions import Fraction as Q
from itertools import product

def lamp(z,y):
    def intensity(n,k):
        dot=n[0]*y+n[1]*z
        half=((dot+n[1])**2/(2*(1+z)))
        return dot*(k+2)*half**(k//2)/8
    normals=[(Q(j,25),Q(24,25)) for j in (7,-7)]
    ref=[intensity(n,2) for n in normals]
    return tuple(tuple(intensity(n,k)-v for n,v in zip(ns,ref))
                 for ns,k in (([(0,1)]*2,2),(normals,4)))


def score(cur,prev,w):
    n,l=[sum(abs(a+w*(b-a)) for a,b in zip(x,y)) for x,y in zip(cur,prev)]
    return (n-l)/2


def cone(now,before):
    # For reversal, some signed projection of the starting winner must
    # strictly exceed every signed projection of its competitor.
    gap=score(now,before,Q(0))
    if not gap:raise ValueError('initial tie')
    k=int(gap>0)
    def line(j,sign):
        return tuple(sum(a*b for a,b in zip(sign,x[j])) for x in (now,before))
    for sign in product((-1,1),repeat=2):
        lo,hi=Q(0),Q(1)
        x,y=line(k,sign)
        for rival in product((-1,1),repeat=2):
            xv,yv=line(1-k,rival)
            a=x-xv
            slope=y-yv-a
            if slope>0:lo=max(lo,-a/slope)
            elif slope<0:hi=min(hi,-a/slope)
            elif a<=0:hi=lo
        if lo<hi:
            assert score(now,before,(lo+hi)/2)*gap<0
            yield lo,hi

def main():
    assert __debug__
    lights={}
    for a,b,c in ((12,5,13),(4,3,5),(3,4,5)):
        for tag,y in (('X',0),('Y+',a),('Y-',-a)):
            lights[f'{b}/{c}'+tag]=lamp(Q(b,c),Q(y,c))
    onset={};same=set();caught=set();grid=[]
    for i,j in product(lights,repeat=2):
        u,v=lights[i],lights[j]
        intervals=list(cone(u,v))
        if intervals:
            bound=min(intervals)[0]
            assert score(u,v,bound)==0
            onset[i,j]=bound
            if score(u,v,0)*score(u,v,1)>0:same.add((i,j))
    for w in map(lambda i:Q(i,4),range(4)):
        gains={(i,j):score(lights[i],lights[j],w) for i,j in product(lights,repeat=2)}
        flip={p for p,g in gains.items() if g*score(lights[p[0]],lights[p[1]],0)<0}
        caught|=flip
        both=sum(min(gains[i,j] for j in lights)<0<max(gains[i,j] for j in lights) for i in lights)
        grid.append((sum(x<0 for x in gains.values()),sum(x>0 for x in gains.values()),sum(x==0 for x in gains.values()),len(flip),both))
    assert grid==[(9,72,0,0,0),(24,57,0,15,5),(35,46,0,30,9),(24,57,0,25,9)]
    assert len(onset)==46 and len(same)==30 and caught<=set(onset)
    assert min(onset.values())==onset['3/5X','4/5Y+']==Q(2104762,39869023)
    missed=set(onset)-caught
    assert len(missed)==11 and len(same & missed)==8
    print('Continuous reversals', len(onset), 'seen on grid',len(caught))
    print('Missed pairs with the same winner at both endpoints',len(same & missed))
    print('current previous first_boundary same_endpoint_winner')
    for i,j in sorted(missed):
        print(i,j,onset[i,j],int((i,j) in same))

if __name__=='__main__':
    main()
