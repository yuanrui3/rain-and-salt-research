"""Pooled schedule frequencies held fixed, conditional mismatch varied by storm."""
from fractions import Fraction as F
from clip_pair import aggregate,read,light,np,ARMS

COMPARISONS = [('both','main'),('both','coarse'),('main','coarse')]


def choices(terms):
    assert len(terms)>0 and len(terms)%2==0
    order = sorted(range(len(terms)),key=lambda i:(terms[i][1]-terms[i][0],i))
    return set(order[:len(order)//2]),set(order[len(order)//2:])


def assess(terms,ids):
    assert len(ids)*2==len(terms)
    return sum(pair[int(i in ids)] for i,pair in enumerate(terms))/len(terms)


def solve(terms):
    small,large = choices(terms)
    lo,hi = [assess(terms,s) for s in (small,large)]
    mid = sum(a+b for a,b in terms)/(2*len(terms))
    assert lo<=mid<=hi and 2*mid==lo+hi
    tie = F(0) if not mid else abs(mid)/(hi-lo) if lo<=0<=hi else None
    if tie is not None:
        assert 0<=tie<=F(1,2)
        assert abs(mid)==tie*(hi-lo)
    return mid,lo,hi,tie


def recover():
    pred,ref = read()
    target = light(ref,'float')[...,9:17].transpose(0,3,4,1,2).reshape(164,128,2)
    arms = {k:light(pred[k],'float')[...,9:17].transpose(0,3,4,1,2).reshape(164,128,4) for k in ARMS}
    for gain in (0,64):
        scores = {}
        for k,y in arms.items():
            z = np.concatenate([target,y],axis=2)
            if gain:
                z = np.minimum(z,1/gain)
            unit = max(v.as_integer_ratio()[1] for v in z.flat)
            values = []
            for rows in z.tolist():
                ints = [[int(F(v)*unit) for v in row] for row in rows]
                a,b,c,d = aggregate(ints)
                values.append((F(a+d,256*unit**2),F(b+c,256*unit**2)))
            scores[k] = values
        yield gain,{pair:[(x-u,y-v) for (x,y),(u,v) in zip(scores[pair[0]],scores[pair[1]])]
                    for pair in COMPARISONS}


def report():
    primary = {}
    for g,table in recover():
        for pair,terms in table.items():
            mid,lo,hi,tie = solve(terms)
            print(g,*pair,*('%.12e'%x for x in (mid,lo,hi)),
                  'none' if tie is None else '%.12e'%tie,int(lo<0<hi))
        primary[g] = table['both','main']
    for a,b in [(0,64),(64,0)]:
        print('transfer',a,b,*('%.12e'%assess(primary[b],ids) for ids in choices(primary[a])))
    print('overlap',len(choices(primary[0])[1]&choices(primary[64])[1]))


if __name__=='__main__':
    report()
