"""Independent exact binary64 rounding and collision counts."""
from fractions import Fraction
from collections import Counter
from shade_probe import fields,rounded,inspect


def main():
    for mode in ('neural','reference','base'):
        values,_ = fields(mode)
        for b in range(4,13):
            fast,errors = rounded(values,b)
            mismatches = []
            pairs = good = 0
            for i,row in enumerate(values):
                exact = [int(Fraction(float(x))*((1<<b)-1)+Fraction(1,2)) for x in row]
                mismatches.extend((i,k) for k,v in enumerate(exact) if v!=fast[i,k])
                histogram = Counter(exact)
                pairs += sum(n*(n-1)//2 for n in histogram.values())
                good += len(histogram)==17
            expected = [(i,8) for i in range(221)] if mode=='base' and b in (4,8,12) else []
            assert mismatches==expected and errors==len(expected)
            print(mode,b,'exact',good,pairs,'fast',*inspect(fast,0)[1:3])


if __name__=='__main__':
    main()
