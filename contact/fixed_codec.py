"""Small exact lookup codec for a fixed ordered start and bounded query length."""
from budget import require_int
from fixed_pair import reachable,key,step


def replay(n,p,steps,limit,exact=False):
    count=0
    for z in steps:
        count+=1
        if type(z) is not int or abs(z)>1 or count>limit:
            raise ValueError('Invalid step or budget exceeded')
        p=step(n,p,z)
    if exact and count!=limit:
        raise ValueError('Past length mismatch')
    return p


class Archive:
    def __init__(self,n,x,y,b,h):
        require_int(n,x,y,b,h)
        if max(x,y)>n:
            raise ValueError('Invalid initial depths')
        self.n,self.start,self.b,self.h=n,(x,y),b,h
        self.labels={}
        self.reps=[]
        for p in sorted(reachable(n,self.start,b)):
            k=key(n,p,h)
            if k not in self.labels:
                self.labels[k]=len(self.reps)
                self.reps.append(p)
        self.bits=(len(self.reps)-1).bit_length()

    def encode(self,past):
        p=replay(self.n,self.start,past,self.b,True)
        return self.labels[key(self.n,p,self.h)]

    def query(self,label,suffix):
        require_int(label)
        if label>=len(self.reps):
            raise ValueError('Unused code')
        a,b=replay(self.n,self.reps[label],suffix,self.h)
        return a-b
