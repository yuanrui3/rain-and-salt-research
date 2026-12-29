"""Compare the sign of each action difference to the order of those differences."""
import numpy as np
from check_direction import read, sign
from direction import SIGNS, classify, inputs, interaction


def audit():
    counts = np.zeros((3,3,3), dtype=int)
    exact = np.zeros((3,2), dtype=int)
    band = exact.copy()
    doubled = np.zeros((2,2), dtype=int)
    for x,y in zip(read('finer.jsonl'),read('pairs.jsonl'),strict=True):
        labels = []
        for j,(rows,index) in enumerate(((x,0),(y,0),(y,1))):
            (_,a,b),(_,c,d) = [r[4][index] for r in rows]
            labels.append([b-a,d-c,(b-d)-(a-c)])
            for order,e in enumerate(labels[-1][:2]):
                exact[j,order] += int(e==0)
                band[j,order] += int(sign(e)=='0')
        group = SIGNS.index(sign(labels[0][2], labels[1][2]))
        for j,t in enumerate(labels):
            counts[j,group,SIGNS.index(sign(t[2]))] += 1
        for order in (0,1):
            f,g = labels[0][order],labels[1][order]
            if sign(f) != '0' and sign(f)==sign(g) and sign(f,g)=='0':
                doubled[order,0] += 1
                doubled[order,1] += int(abs(g) >= 2*abs(f))
    return counts, exact, band, doubled


def run():
    counts, exact, band, doubled = audit()
    data = inputs()
    effects = {k:interaction(v) for k,v in data.items()}
    fixed = classify(effects[2],effects[10])
    print('step group negative zero positive')
    for j,step in enumerate((2,10,60)):
        comparison = classify(effects[step])
        for i,s in enumerate(SIGNS):
            values = [(comparison[fixed==s]==u).sum() for u in SIGNS]
            np.testing.assert_array_equal(values, counts[j,i])
            print(step,s,*values)
        change = np.diff(data[step],axis=2)[:,:,0]
        np.testing.assert_array_equal((change==0).sum(0),exact[j])
        np.testing.assert_array_equal((abs(change)<=1e-12).sum(0),band[j])
        print('exact_then_band',step,*exact[j],*band[j])
    a,b = [np.diff(data[k],axis=2)[:,:,0] for k in (2,10)]
    mask = (classify(a)!='0') & (classify(a)==classify(b)) & (classify(a,b)=='0')
    np.testing.assert_array_equal(mask.sum(0), doubled[:,0])
    np.testing.assert_array_equal((mask & (abs(b)>=2*abs(a))).sum(0), doubled[:,1])
    for name,row in zip(('wet','cold'),doubled,strict=True):
        print('unresolved_same_sign_then_doubled',name,*row)


if __name__ == '__main__':
    run()
