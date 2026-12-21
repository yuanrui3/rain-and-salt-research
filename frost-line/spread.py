"""Retrospective checks for the effect of zero reported spreads."""
import sys
from fractions import Fraction as F
from pathlib import Path
from measure import read, classify, HERE, BANDS


def slope_test(rows, pair, level):
    i,j = pair
    rects = [(r[i][0]-level*r[i][1],r[i][0]+level*r[i][1],
              r[j][0]-level*r[j][1],r[j][0]+level*r[j][1]) for r in rows]
    if max(v[0] for v in rects)<=min(v[1] for v in rects):
        return True
    for sign in (1,-1):
        # For y=b+sign*m*x, m>=0, every lower intercept must be
        # <= every upper intercept. This gives one interval in m.
        data = [(x,X,y,Y) if sign==1 else (-X,-x,y,Y) for x,X,y,Y in rects]
        lo,hi = F(0),None
        for _,X,y,_ in data:
            for x,_,_,Y in data:
                gap, dx = y-Y, X-x
                if dx>0:
                    lo=max(lo,gap/dx)
                elif dx<0:
                    hi=gap/dx if hi is None else min(hi,gap/dx)
                elif gap>0:
                    hi=F(-1)
                if hi is not None and hi<lo:
                    break
            if hi is not None and hi<lo:
                break
        else:
            return True
    return False


def area(rows,i,j):
    (x,y),(u,v),(s,t) = [(r[i][0],r[j][0]) for r in rows[:3]]
    return (u-x)*(t-y)-(v-y)*(s-x)


def run(source):
    print('file positive zeros noncollinear SD 450+550 450+750 550+750 joint')
    for line in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = line.split()
        rows = read(source/name,digest)
        pos = [r for r in rows if all(s>0 for x,s in r)]
        zeros = [r for r in rows if all(s==0 for x,s in r)]
        assert pos+zeros==rows and len(zeros)>=3
        nonzero = sum(area(zeros,i,j)!=0 for i,j in BANDS[:3])
        summary = list(classify(pos))
        assert summary==list(classify(pos[::-1]))
        for level,flags in summary:
            assert [slope_test(pos,p,level) for p in BANDS[:3]]==flags[:3]
            print(name,len(pos),len(zeros),nonzero,level,*(int(f) for f in flags))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions and the directory of six text files')
    run(Path(sys.argv[1]))
