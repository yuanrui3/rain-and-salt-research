"""Exact two-sample test with one physically shared previous light."""
from itertools import product
from math import floor
from settling import signals,rounded,table,gap

def compare(samples,history,copy_reference):
    total=0
    for values,prior in zip(samples,history,strict=True):
        h=tuple(rounded(s) for s in prior)
        if copy_reference:h=(h[0],)*3
        out=[table(z,8,'each')[start] for z,start in zip(values,h,strict=True)]
        direct=list(h)
        for j in range(1,65):
            direct=[floor((prev+x+1)/2) for prev,x in zip(direct,values,strict=True)]
            if j in (8,16,64):assert out==direct
        total+=gap(*out)
    return total

def report():
    assert __debug__
    lights=list(signals())
    for copy in (False,True):
        print('reference starts' if copy else 'own starts')
        summary=[0,0,0]
        for name,values in lights:
            fixed=sum(gap(*map(rounded,row)) for row in values)
            assert fixed!=0
            cases={prev:compare(values,h,copy) for prev,h in lights}
            print(name,fixed,min(cases.values()),max(cases.values()))
            for prev,score in cases.items():
                index=0 if score*fixed>0 else 1 if score==0 else 2
                summary[index]+=1
                if index:print('  ',prev,score)
        print('agree tie opposite',*summary)
    rows=dict(lights)['5/13X']
    assert rows[0]==rows[1]
    extremes=[]
    for prior in product((0,255),repeat=3):
        states=prior
        for _ in range(8):
            states=tuple(floor((p+x+1)/2) for p,x in zip(states,rows[0],strict=True))
        extremes.append((2*gap(*states),prior,states))
    assert min(extremes)[0]==-2
    print('independent minimum with same start on both samples',min(extremes))

if __name__=='__main__':report()
