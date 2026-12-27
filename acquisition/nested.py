"""Invented scalar intensity control. No simulator, fitting or archived measurements."""
from fractions import Fraction as F
from itertools import product

# Labels refer to the longer window relative to the shorter window.
SIZES = {'lower': (2,1), 'tie': (1,1), 'higher': (1,2)}
COMMON = (1,1,1,1)
INTERACTION = (-1,1,1,-1)
SIGNS = {'lower': (INTERACTION,COMMON), 'tie': (COMMON,COMMON),
         'higher': (COMMON,INTERACTION)}


def samples(a,b,c,d):
    """Signed 90 and 120 s deviations in thirtieths, first close and then matched."""
    def segment(n,total,residual):
        assert abs(total)<n and abs(residual)<F(1,2)
        for j in range(n):
            level = 128 + (1 if total>0 else -1)*(j<abs(total))
            yield level-residual
    yield from segment(30,4*b-3*a,F(4*d-3*c,30))
    yield from segment(60,3*a,F(3*c,60))
    yield from segment(30,0,F(0))


def signals(inputs,outputs):
    for row in range(4):
        values = [SIZES[p][j]*SIGNS[q][j][row]
                  for p,q in zip(inputs,outputs,strict=True) for j in range(2)]
        yield list(samples(*values))


def measure(rows):
    assert len(rows)==4
    for x in rows:
        assert len(x)==120 and x[-1]==128
        assert all(0<=v<=255 and abs(v-round(v))<F(1,2) for v in x)
    absolute = []
    rankings = []
    for close in (True,False):
        pooled,interaction = [],[]
        for n in (90,120):
            errors = []
            for x in rows:
                observed = F(sum(map(round,x[-n:])),n)
                target = x[-1] if close else sum(x[-n:])/n
                errors.append(observed-target)
            absolute.append(tuple(map(abs,errors)))
            pooled.append(sum(a*a for a in errors)/4)
            a,b,c,d = errors
            interaction.append(abs((c-d)-(a-b)))
        rankings.append(tuple('lower' if t<s else 'higher' if t>s else 'tie'
                              for s,t in (pooled,interaction)))
    return tuple(zip(*rankings)),tuple(absolute)


def test():
    seen = set()
    for inputs in product(SIZES,repeat=2):
        magnitudes = set()
        for outputs in product(SIGNS,repeat=2):
            ranks,absolute = measure(list(signals(inputs,outputs)))
            assert ranks==(inputs,outputs)
            seen.add(ranks)
            magnitudes.add(absolute)
        expected = tuple((F(size,30),)*4 for p in inputs for size in SIZES[p])
        assert magnitudes=={expected}
    assert len(seen)==81


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    print('PASS all 81 nested exposure rankings with fixed absolute errors per input')
