"""Post hoc check using exact sixteenth-unit arithmetic and no shader calls."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path


def code(v):
    return int(255*v+Q(1,2))


def transition(x,y,first,hit):
    initial = 4 if y>=0 else 0
    dose = 8*int(hit)
    if x>0:
        return initial+dose
    return initial//2+dose if first else (initial+dose)//2


def contrast(row):
    return row[3]-row[2]-row[1]+row[0]


text = Path(__file__).with_name('OffsetCodesResults.md').read_text()
assert Q(.09+.42*.5)<Q(3,10)
assert code(Q(.09+.42*.5))==76 and code(Q(3,10))==77
for first,name in [(False,'stamp first'),(True,'wash first')]:
    discrepancies = []
    exact = binary = 0
    for x,y in product(range(-8,9),range(-6,7)):
        if 4*x*x+9*y*y>144:
            continue
        a,b = [],[]
        for offset,hit in product((0,1),repeat=2):
            d = transition(x,y,first,hit)+offset
            # 255 times (9/100 + 42d/1600), plus half, then floor.
            rational = (255*(144+42*d)+800)//1600
            floating = code(Q(.09+.42*(d/16)))
            if rational!=floating:
                discrepancies.append((d,offset,hit,rational,floating))
            a.append(rational)
            b.append(floating)
        assert abs(contrast(a))<=1 and abs(contrast(b))<=1
        exact += int(contrast(a)!=0)
        binary += int(contrast(b)!=0)
    count = 30 if first else 13
    assert discrepancies==[(8,0,1,77,76)]*count
    assert exact==49 and binary==49-count
    assert f'| {name} | linear | 0 | {count} | {count} |' in text
    assert f'| {name} | linear | all 73 | {binary} | 0 | 0 | {73-binary} |' in text
    print(name,'linear roughness changes, binary and rational',binary,exact)
