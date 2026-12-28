"""Signed coordinate precision on the same 33 inspected folds."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import numpy as np
from drift_order_folds import HERE,predictions,describe
from drift_order_xy import reconstruct

PLAN = 'a5157c72fd4027baea2fa03c7a501412de4db27dd98b008f4db393c3c86cf8f6'
CONFIG = tuple(product((1,8),(8,10,12,16)))


@lru_cache(None)
def code(x,scale,bits):
    m = (1<<(bits-1))-1
    n,d = x.as_integer_ratio()
    if abs(n)*scale>d:
        raise ValueError('outside range')
    a,r = divmod(n*m*scale,d)
    return a+int(2*r>d or (2*r==d and a%2))


def encode(x,scale,bits,values,index):
    bad = np.count_nonzero((x[...,2]<=0)|(np.abs(x[...,:2])*scale>1).any(axis=-1))
    if bad:
        return None,bad
    m = (1<<(bits-1))-1
    levels = np.array([code(float(v),scale,bits) for v in values],dtype=np.float64)
    xy = (levels/(m*scale)).astype(np.float32)[index.reshape(-1)].reshape(x[...,:2].shape)
    bad = np.count_nonzero((xy*xy).sum(axis=-1)>1)
    if bad:
        return None,bad
    work = x.copy()
    work[...,:2] = xy
    return next(reconstruct(work))[1],0


def measure(x,flags):
    delta = (x[:,:,2]-x[:,:,3])-(x[:,:,0]-x[:,:,1])
    power = (delta*delta).sum(axis=-1).mean(axis=-1)
    return describe(*np.sqrt(power.mean(axis=1)),flags),np.sqrt(power)<=1e-12


def main():
    assert __debug__ and sha256((HERE/'DriftOrderFixedPlan.md').read_bytes()).hexdigest()==PLAN
    print('assignment scale bits payload invalid main both gap direction joint max_error',
          'main_zero both_zero main_lost both_lost main_new both_new')
    archive = (HERE/'drift-order-folds.txt').read_text().splitlines()
    rows = {}
    for k,x,flags in predictions():
        original,before = measure(x,flags)
        prior = archive[5*k+1].split()
        assert prior[:2]==[str(k),'base'] and prior[5:]==[original[3],str(original[4])]
        np.testing.assert_allclose(original[:3],list(map(float,prior[2:5])),rtol=0,atol=1e-16)
        values,index = np.unique(x[...,:2],return_inverse=True)
        for scale,bits in CONFIG:
            y,bad = encode(x,scale,bits,values,index)
            if bad:
                print(k,scale,bits,2*bits,bad)
                continue
            stats,after = measure(y,flags)
            err = np.linalg.norm(y-x,axis=-1).max()
            rows[k,scale,bits] = original,stats,err
            print(k,scale,bits,2*bits,bad,*(f'{v:.14e}' for v in stats[:3]),*stats[3:],
                  f'{err:.12e}',*after.sum(axis=1),*(after & ~before).sum(axis=1),
                  *(before & ~after).sum(axis=1))
    print('scale bits invalid LL LT LH TL TT TH HL HT HH joint_changed max_error new_flips')
    for j,(scale,bits) in enumerate(CONFIG):
        counts = Counter()
        errors,flips = [],[]
        for k in range(1,33):
            if (k,scale,bits) not in rows:
                continue
            a,b,err = rows[k,scale,bits]
            counts[a[3]+b[3]] += 1
            counts['joint'] += a[4]!=b[4]
            errors.append(err)
            if bits!=8 and a[3]!=b[3] and (k,*CONFIG[j-1]) in rows:
                _,prev,old = rows[k,*CONFIG[j-1]]
                if old>err and a[3]==prev[3]:
                    flips.append(k)
        print(scale,bits,32-len(errors),*(counts[i+j] for i in 'LTH' for j in 'LTH'),
              counts['joint'],f'{max(errors):.12e}' if errors else '-',
              ','.join(map(str,flips)) or '-')


if __name__=='__main__':
    main()
