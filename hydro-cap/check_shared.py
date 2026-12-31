"""Tiny rational controls on a shared initial deficit. No dynamics or fitting."""
from fractions import Fraction as F

LO, HI = F(7), F(9)


def sweep(members, width):
    intervals = [(max(LO,p-width), min(HI,p+width)) for p in members]
    starts, ends = {}, {}
    for a,b in intervals:
        if a > b:
            continue
        starts[a] = starts.get(a,0)+1
        ends[b] = ends.get(b,0)+1
    keys = sorted({LO,HI,*starts,*ends})
    scores = {}
    live = 0
    for i,x in enumerate(keys):
        live += starts.get(x,0)
        scores[x] = F(live,len(members))
        live -= ends.get(x,0)
        if i+1 < len(keys):
            scores[(x+keys[i+1])/2] = F(live,len(members))
    assert live == 0
    possible = sum(a<=b for a,b in intervals)
    certain = sum(a==LO and b==HI for a,b in intervals)
    return scores, (F(certain,len(members)), F(possible,len(members))), keys


def direct(d, members, w):
    c = F('59.4')
    wins = 0
    for p in members:
        # Divide both sides of the soil criterion by the common retention.
        accepted = min(d,10,p)
        wins += int(c-d+accepted >= c-w and p-accepted <= w)
    return F(wins,len(members))


def check():
    half,third = F(1,2),F(1,3)
    main = (7,8,9)
    for members,independent,shared in (
        (main,(third,1),(2*third,1)), ((6,10),(0,1),(0,half)),
        ((7,9),(0,1),(half,1)), ((2,3),(0,0),(0,0))):
        values,separate,keys = sweep(members,F(1))
        assert separate == independent
        assert (min(values.values()), max(values.values())) == shared
        assert all(score == direct(x,members,1) for x,score in values.items())
        if members == (7,9):
            assert max(v for x,v in values.items() if x not in keys) == half
            assert [x for x,v in values.items() if v > half] == [8]
    keys = sorted(set(sweep(main,F(1))[2]+sweep(main,half)[2]))
    grid = keys+[(a+b)/2 for a,b in zip(keys,keys[1:])]
    tied = []
    for x in grid:
        a,b = direct(x,main,1),direct(x,main,half)
        assert a >= b and a > half
        if a == b:
            assert a == 2*third
            tied.append(x)
    assert tied == [F('7.5'),F('8.5')]
    print('PASS joint deficit extrema, singleton decisions and route ties')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
