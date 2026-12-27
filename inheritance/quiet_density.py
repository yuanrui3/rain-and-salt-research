"""Upper bound on the number of split stamps from the parity constraint."""
from quiet_spacing import histories

PREFIX = (18,48,336,17520)


def earliest(n):
    # First m>n with 2*3**m > 4**n.
    m = n+1
    lhs,rhs = 2*3**m,1<<(2*n)
    while lhs<=rhs:
        lhs *= 3
        m += 1
    return m


def greedy(length):
    out = []
    n = 0
    while n<length:
        out.append(n)
        n = earliest(n)
    return out


def report():
    masks = histories()
    print('true',*(max((w&((1<<n)-1)).bit_count() for w in masks) for n in range(1,19)))
    print('relaxed',*(len(greedy(n)) for n in range(1,19)))
    for n in PREFIX:
        count = len(greedy(n))
        print(n,count,format(count/n,'.8f'))


if __name__=='__main__':
    report()
