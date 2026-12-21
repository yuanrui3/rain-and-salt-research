"""Check conditional differences by explicit assignment and permutation."""
from itertools import combinations, product
from fractions import Fraction as Q
from pathlib import Path
from allocation import split,read,avg,summary,envelope,SITES,TILES


def assignments():
    # Exercise every ordered pair of four binary maps of site losses.
    masks = [set(indices) for k in range(1,4) for indices in combinations(range(4),k)]
    count = 0
    for x in product(range(2),repeat=8):
        d,b = x[:4],x[4:]
        def cost(mask):
            return Q(sum(b[i] if i in mask else d[i] for i in range(4)),4)
        losses = [cost(m) for m in masks]
        for m,l in zip(masks,losses):
            parts = split(Q(sum(d),4),Q(sum(b),4),l,Q(len(m),4))
            direct = Q(sum(b[i]-d[i] for i in range(4) if i not in m),4-len(m))
            basis = Q(sum(b[i]-d[i] for i in m),len(m))
            blind = [loss for z,loss in zip(masks,losses) if len(z)==len(m)]
            random_mean = sum(blind)/len(blind)
            assert tuple(parts)==(direct,basis,Q(sum(b),4)-random_mean,random_mean-l,Q(sum(b),4)-l)
            count += 1
    assert count==3584
    for f in (0,1):
        try:
            split(Q(1),Q(0),Q(1,2),f)
        except ValueError:
            continue
        raise AssertionError('accepted an absent choice')


def subsets(values):
    # Independent integer enumeration of all 65,535 nonempty subsets.
    gaps = [sum(values[p,s].gap for p in TILES)/8 for s in SITES]
    from math import lcm
    factor = lcm(*(x.denominator for x in gaps))
    integers = [int(factor*x) for x in gaps]
    for k,lo,hi in envelope(values):
        sums = [sum(row) for row in combinations(integers,k)]
        assert (lo,hi)==(Q(min(sums),factor*k),Q(max(sums),factor*k))


def main():
    assignments()
    text = Path(__file__).with_name('scores.txt').read_text()
    flags, v = read(text)
    subsets(v)
    # Weight pooled contributions before averaging. A single share need not work.
    for subset in (SITES,((0,0),)):
        s = summary(v,subset)
        assert s.mix+s.placement==s.gap
    rows = text.splitlines()
    for n,j,bad in [(6,4,'0'),(7,5,'63'),(15,3,'72815'),(16,2,'8'),
                    (17,6,'-1'),(18,6,'0.5'),(18,4,'unrecognized')]:
        trial = rows.copy()
        parts = trial[n].split()
        assert parts[j]!=bad
        parts[j]=bad
        trial[n]=' '.join(parts)
        try:
            read('\n'.join(trial))
        except ValueError:
            continue
        raise AssertionError('accepted modified row')
    print('PASS 3,584 allocations, all 65,535 position subsets and seven altered rows')


if __name__=='__main__':
    main()
