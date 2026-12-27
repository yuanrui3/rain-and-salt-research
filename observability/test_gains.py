"""Independent quadratic interpolation and direct prediction contrasts."""
from fractions import Fraction as F
from gains import evaluate
from gain_quartet import score


def minus(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))


def sq(x):
    return sum(a*a for a in x)


def fit(x,y):
    c,d,e = (sq(minus([g*a for a in x],y)) for g in range(3))
    a = F(e-2*d+c,2)
    b = d-c-a
    return max(F(0),-b/(2*a)) if a else F(0)


def oracle(images, targets, mode):
    if mode == 'shared':
        gains = [fit(sum(images,()),sum(targets,()))]*len(images)
    elif mode == 'fixed':
        gains = [1]*len(images)
    else:
        gains = [fit(x,y) for x,y in zip(images,targets,strict=True)]
    out = [tuple(g*v for v in x) for g,x in zip(gains,images,strict=True)]
    endpoint = sq(minus(sum(out,()),sum(targets,())))
    pairs = [minus(out[i],out[i+1]) for i in range(0,len(out),2)]
    truth = minus(*targets[:2])
    contrast = sum(sq(minus(pair,truth)) for pair in pairs)
    if len(out)==2:
        return (*gains,endpoint,contrast)
    return endpoint,contrast,sq(minus(*pairs))


def check():
    a,b = (1,2),(2,1)
    z = (0,0)
    for mode in ('fixed','shared','separate'):
        for p in [(a,a),((2,4),(4,8)),(z,z),((2,3),(3,5))]:
            assert evaluate(sum(p,()),mode) == oracle(p,(a,(2,4)),mode)
        for name,p in [('repeat',(a,b)),('offset',((2,2),(3,1))),
                       ('scale',((2,4),(6,3))),('zero',(z,z))]:
            assert score(name,mode) == oracle((a,b)+p,(a,b)*2,mode)
    assert score('offset','fixed') == (2,0,0)
    assert score('offset','separate') == (F(3,5),F(1,5),F(1,5))
    assert score('scale','fixed') == (25,9,9)
    assert score('scale','separate') == (0,0,0)


def check_tables():
    from pathlib import Path
    lines = Path(__file__).with_name('RegisteredAppearance.md').read_text().splitlines()
    rows = [[cell.strip() for cell in line.strip('|').split('|')]
            for line in lines if line.startswith('| ')]
    modes = ('fixed','shared','separate')
    assert len(rows) == 9
    for row, mode in zip(rows[1:4],modes,strict=True):
        x,y = row[1].split(' and ')
        assert tuple(map(F,(x,y,*row[2:]))) == evaluate((1,2,1,2),mode)
    for row, name in zip(rows[5:],('repeat','offset','scale','zero'),strict=True):
        for cell, mode in zip(row[1:],modes,strict=True):
            assert tuple(map(F,cell.split(', '))) == score(name,mode)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    print('24 exact gain comparisons passed')
    check_tables()
    print('Both gain tables verified')
