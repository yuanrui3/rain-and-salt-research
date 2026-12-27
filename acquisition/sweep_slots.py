"""Four equal-cost replays with a common single-sweep dropout."""
from itertools import permutations,combinations_with_replacement
import numpy as np
import study,speed


def designs():
    pairs = []
    for p in permutations(range(4)):
        q = tuple(3-v for v in p)
        if p<q:
            pairs.append((p,q))
    for x,y in combinations_with_replacement(pairs,2):
        covered = all(len(set(a))==4 for a in zip(*(x+y)))
        yield 'covered' if covered else 'repeat' if x==y else 'other',x+y


def errors(mode,values):
    model = study.load_model()
    mat = np.array([study.evaluate(study.UV,f,0,1,model,mode) for f in values.flat])
    images = study.shade(mat.reshape(*values.shape,16,4))
    diff = images[:,:,0]-images[:,:,1]
    contrast = diff[1]-diff[0]
    return contrast[1:]-contrast[0]


def score(err,design):
    by_lamp = err.transpose(0,2,1)
    all_rows = by_lamp[np.array(design),np.arange(4)]
    total = all_rows.sum(axis=0)
    return study.rms(total/4),max(study.rms((total-row)/3) for row in all_rows)


def decision(a,b):
    if max(a)+1e-10<min(b):
        return 'better'
    if min(a)>max(b)+1e-10:
        return 'worse'
    if max(a+b)-min(a+b)<=1e-10:
        return 'tied'
    return 'mixed'


def report(check=None):
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                values = speed.samples(scale)
                if byte:
                    values = np.rint(255*values)/255
                err = errors(mode,values)
                result = {d:(kind,score(err,d)) for kind,d in designs()}
                if check:
                    check(mode,byte,scale,values,err,result)
                groups = {}
                print(mode,'byte' if byte else 'continuous',scale)
                for label in ('covered','repeat','other'):
                    rows = [r for k,r in result.values() if k==label]
                    groups[label] = list(map(list,zip(*rows)))
                    print(label,len(rows),*(format(f(v),'.10g') for v in groups[label] for f in (min,max)))
                print(*(decision(a,b) for a,b in zip(groups['covered'],groups['repeat'])))


if __name__=='__main__':
    report()
