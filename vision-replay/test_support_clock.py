"""Brute-force toy reference independent of endpoint formulas and score code."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support_clock import membership, relevant


def check():
    pairs = grids = 0
    for left in range(-2,3):
        for right in range(left+1,left+5):
            for h in (1,2,4):
                events = range(left+1,right+1)
                for a in range(-5,11):
                    for b in range(a,12):
                        cases = [(c<=t<c+h,int(t<c)) for c in events for t in range(a,b+1)]
                        labels = {v for _,v in cases}
                        ref = any(x for x,_ in cases),all(x for x,_ in cases),(
                            labels.pop() if len(labels)==1 else None)
                        assert membership(a,b,left,right,h)==ref
                        pairs += 1
                for step,width in ((3,1),(3,3),(5,2)):
                    for lead,tail in ((0,0),(1,2),(6,3)):
                        lo,hi = relevant(2,step,width,lead,tail,left,right,h)
                        hits = [i for i in range(-9,10) if any(
                            c<=2+i*step+offset+shift<c+h for c in events
                            for offset in range(width) for shift in range(-lead,tail+1))]
                        assert list(range(lo,hi+1))==hits
                        grids += 1
    s = 10**9
    ms = 10**6
    def edges(c,d=0,p=0):
        return relevant(4*s,s,50*ms,d,p,c-1,c,2*s)
    last = 3*s+50*ms-1
    assert edges(last)[0]==-1 and edges(last+1)[0]==0
    assert edges(last+1,p=2*ms)[0]==-1
    c = 4*s-5*ms
    assert edges(c,5*ms)[1]==1 and edges(c+1,5*ms)[1]==2
    print('PASS',pairs,'intervals,',grids,'grids and nanosecond edges')


if __name__=='__main__':
    assert __debug__
    check()
