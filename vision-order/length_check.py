"""Length-five counterexample search. No imports from the four-observation code."""
from fractions import Fraction as F
from itertools import product


def forward(word,d):
    a,b = 1,1
    for i,x in enumerate(word):
        if i:
            a,b = (d-1)*a+b,a+(d-1)*b
        a *= 3 if x==0 else 1
        b *= 3 if x==1 else 1
    return a,b


def direct(word,d):
    masses = [0,0]
    for latent in product((0,1),repeat=len(word)):
        same = sum(x==y for x,y in zip(latent,latent[1:]))
        correct = sum(x==y for x,y in zip(word,latent))
        masses[latent[-1]] += (d-1)**same * 3**correct
    return tuple(masses)


def check():
    for d in (16,8,4):
        for length in (4,5):
            joint = {}
            for w in product((0,1),repeat=length):
                joint[w] = forward(w,d)
                assert direct(w,d)==joint[w]
            assert sum(map(sum,joint.values()))==2*d**(length-1)*4**length
            for last,count in product((0,1),range(length)):
                group = {w:v for w,v in joint.items() if w[-1]==last and sum(w[:-1])==count}
                p = {''.join(map(str,w)):F(b,a+b) for w,(a,b) in group.items()}
                pooled = F(sum(b for a,b in group.values()), sum(map(sum,group.values())))
                if length==4:
                    assert all((2*x>=1)==(2*pooled>=1) for x in p.values())
                elif last==count==1:
                    print('q',F(1,d),'pooled',pooled,'ordered',*(k+'='+str(p[k]) for k in sorted(p)))
    print('PASS transitions, emissions, total mass and four-bit vote controls')


if __name__=='__main__':
    assert __debug__
    check()
