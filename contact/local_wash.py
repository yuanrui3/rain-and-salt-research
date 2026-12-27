"""One unrestricted site among synchronized integer wash responses."""
from math import comb
from itertools import product
from shared_wash import base,classes,joint,width
from test_shared_wash import actual


def totals(n,m):
    b = base(n)
    ss = list(classes(n).values())
    s = sum(ss)
    shared = joint(n,m)
    both = sum(x*(s-x) for x in ss)
    tied = comb(m,2)*b**(m-2)*both if m>=2 else 0
    unique = sum(comb(m,k)*k*b**(m-k)*sum(x**(k-1)*(s-x) for x in ss)
                 for k in range(3,m+1))
    naive = shared+m*sum(((b+x)**(m-1)-b**(m-1))*(s-x) for x in ss)
    total = shared+tied+unique
    assert total==naive-tied and shared<=total<=(s+b)**m
    return total,naive


def valid(labels):
    active = [x for x in labels if x]
    return not active or max(active.count(x) for x in active)>=len(active)-1


def verify(n):
    sets = [actual(n,word) for k in range(5) for word in product((2,3),repeat=k)]
    rows = sorted(set.union(*sets))
    index = {row:i for i,row in enumerate(rows)}
    # Column i represents all admissible second sites paired with site i.
    paired = [0]*len(rows)
    labels = []
    for group in sets:
        mask = sum(1<<index[x] for x in group)
        for x in group:
            paired[index[x]] |= mask
    for row in rows:
        jumps = [i for i in range(1,n+1) if row[i]!=row[i-1]]
        labels.append(jumps[1]-jumps[0] if len(jumps)>1 else 0)
    full = (1<<len(rows))-1
    expected = {pair:sum(1<<i for i,x in enumerate(labels) if valid((*pair,x)))
                for pair in product(set(labels),repeat=2)}
    total = 0
    for i,j in product(range(len(rows)),repeat=2):
        mask = full if (paired[i]>>j)&1 else paired[i]|paired[j]
        assert mask==expected[labels[i],labels[j]]
        total += mask.bit_count()
    assert total==totals(n,3)[0]
    print('triples',n,total)


def main():
    for n in range(3,7):
        verify(n)
    assert not valid((1,1,2,2)) and valid((1,1,1,2))
    print('sites shared_bits bytes local_bits bytes independent_bits bytes naive_excess_bits labeled_bits')
    for m in (1,2,3,4,8,16,64):
        t,naive = totals(255,m)
        label = width(m)+width(joint(255,m-1))+25
        assert width(t)<=label
        sizes = (joint(255,m),t,joint(255,1)**m)
        print(m,*(v for size in sizes for v in (width(size),(width(size)+7)//8)),
              width(naive)-width(t),label)


if __name__=='__main__':
    main()
