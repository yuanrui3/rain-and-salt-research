"""Finite sanity check of PassageLemma.md, independent of pond or graph inputs."""
from itertools import product


def last(values,thresholds,prune):
    return max((i for i,(v,t) in enumerate(zip(values,thresholds,strict=True),1)
                if v>=t and (not prune or v>max(values[i:],default=-1))),default=None)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    schedules = comparisons = 0
    for n in range(1,5):
        for thresholds in product((1,2,3),repeat=n):
            schedules += 1
            decreasing = all(a>=b for a,b in zip(thresholds,thresholds[1:]))
            exact = True
            for values in product(range(4),repeat=n):
                comparisons += 1
                if last(values,thresholds,True)!=last(values,thresholds,False):
                    exact = False
            assert exact==decreasing
    print(schedules,'threshold schedules and',comparisons,'level comparisons verified')
