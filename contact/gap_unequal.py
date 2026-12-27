"""Compare unequal bounded drift to exact common integer transcripts."""
from itertools import product


def check(x,y,n,r,a,b):
    point = [(max(0,u-r,v-r),min(n,u+r,v+r)) for u,v in zip(x,y,strict=True)]
    step = []
    for i,(p,q) in enumerate(zip(a,b,strict=True)):
        u,v = x[i+1]-x[i],y[i+1]-y[i]
        step.append((max(u-p,v-q),min(u+p,v+q)))
    if any(l>h for l,h in point+step):
        return False,False,False
    lo,hi = point[0]
    for (l,h),(u,v) in zip(point[1:],step,strict=True):
        lo,hi = max(l,lo+u),min(h,hi+v)
        if lo>hi:
            break
    spans = True
    for i,(l,h) in enumerate(point):
        for j in range(i+1,len(point)):
            if l+sum(z[0] for z in step[i:j])>point[j][1]:
                spans = False
            if h+sum(z[1] for z in step[i:j])<point[j][0]:
                spans = False
    return True,lo<=hi,spans


def support(x,limits,strings):
    out = set()
    for z in strings:
        errors = [p-q for p,q in zip(z,x,strict=True)]
        if max(map(abs,errors))<=1 and all(abs(errors[i+1]-errors[i])<=w
                                          for i,w in enumerate(limits)):
            out.add(z)
    return out


def main():
    print('candidate local propagation spans',*check((0,1,0),(2,0,2),2,1,(1,2),(2,1)))
    print('length assignments local_ok false_positive last_local last_false equal_local equal_false')
    for t in range(2,5):
        strings = list(product(range(3),repeat=t))
        limits = list(product((1,2),repeat=t-1))
        sets = {(x,a):support(x,a,strings) for x in strings for a in limits}
        total = local = bad = last = lastbad = equal = equalbad = 0
        for (x,a),(y,b) in product(sets,repeat=2):
            total += 1
            ok,path,spans = check(x,y,2,1,a,b)
            oracle = not sets[x,a].isdisjoint(sets[y,b])
            assert path==spans==oracle and (ok or not path)
            if ok:
                local += 1
                bad += not path
                if a[:-1]==b[:-1]:
                    last += 1
                    lastbad += not path
                if a==b:
                    equal += 1
                    equalbad += not path
        print(t,total,local,bad,last,lastbad,equal,equalbad)


if __name__=='__main__':
    main()
