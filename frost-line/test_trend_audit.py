from random import Random
from trend import study
from trend_audit import limits


def main():
    rng = Random(5137)
    for n in [2,3,4,8,17,33]:
        for trial in range(10):
            temps = [rng.randrange(2*trial+1) for _ in range(n)]
            intervals = [[tuple(sorted([rng.randrange(20),rng.randrange(20)]))
                          for _ in range(3)] for _ in temps]
            assert limits(temps,intervals)==study(intervals,temps)
    print('PASS integer cross products against exact history slopes for 60 constructed records')


if __name__=='__main__':
    main()
