from skip_audit import direct
from test_skip import brute,boxes
from itertools import product
from random import Random


def main():
    for t in product(range(3),repeat=5):
        for y in product(range(2),repeat=4):
            rows = boxes((0,)+y)
            assert direct(t,rows)==brute(t,rows)[2:]
    rng = Random(331)
    for n in range(5,10):
        for _ in range(12):
            temps = [rng.randrange(12) for _ in range(n)]
            rows = [[tuple(sorted((rng.randrange(9),rng.randrange(9)))) for _ in range(3)] for _ in temps]
            assert direct(temps,rows)==brute(temps,rows)[2:]
    print('PASS 3888 discrete fixtures and 60 multi-band comparisons with exhaustive subsets')


if __name__=='__main__':
    main()
