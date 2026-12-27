"""Linear scale controls for the four-image comparison."""
from gains import gain

TARGET = (1,2,2,1)*2
SECOND = dict(repeat=(1,2,2,1), offset=(2,2,3,1),
              scale=(2,4,6,3), zero=(0,0,0,0))
WIDTH = dict(fixed=1, shared=8, separate=2)


def score(case, mode):
    pred = TARGET[:4] + SECOND[case]
    n = WIDTH[mode]
    errors = []
    for start in range(0,8,n):
        p = pred[start:start+n]
        t = TARGET[start:start+n]
        g = 1 if mode == 'fixed' else gain(p,t)
        errors.extend(g*x-y for x,y in zip(p,t,strict=True))
    contrast = [errors[i]-errors[i+2] for i in (0,1,4,5)]
    return (sum(e*e for e in errors), sum(e*e for e in contrast),
            sum((contrast[i+2]-contrast[i])**2 for i in (0,1)))


if __name__ == '__main__':
    for case in SECOND:
        for mode in WIDTH:
            print(case, mode, *score(case, mode))
