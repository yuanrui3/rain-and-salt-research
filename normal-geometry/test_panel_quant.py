"""Scalar replay using dual vectors and independently assembled light rows."""
from math import fsum, sqrt
from pathlib import Path
from score import observations


def rows():
    yield 'high', [(3,0,4),(-3,0,4),(0,3,4)], [
        (5/6,-5/6,5/8),(-5/6,-5/6,5/8),(0,5/3,0)]
    r = sqrt(3)
    yield 'ring', [(2,0,2),(-1,r,2),(-1,-r,2)], [
        tuple(v*sqrt(2)/3 for v in row) for row in [(2,0,1),(-1,r,1),(-1,-r,1)]]
    axes = [(0,0,1),(0,-1,0),(1,0,0),(-1,0,0),(0,1,0)]
    yield 'axes', axes, axes


def main():
    lines = Path(__file__).with_name('panel-quant.txt').read_text().splitlines()
    assert len(lines)==14 and lines[-1]=='ring wins 4'
    for arm,frost,_,fields in observations():
        for name,lights,dual in rows():
            errors = []
            lost = 0
            unit = [tuple(t/sqrt(sum(x*x for x in l)) for t in l) for l in lights]
            for field in fields.tolist():
                for i in [0,2]:
                    for a,b in zip(field[i],field[i+1],strict=True):
                        def image(v):
                            return [round(255*max(0,fsum(x*y for x,y in zip(v,l)))) for l in unit]
                        delta = [x-y for x,y in zip(image(a),image(b))]
                        pred = [fsum(t*x for t,x in zip(delta,d))/255 for d in zip(*dual)]
                        exact = [x-y for x,y in zip(a,b)]
                        errors.append(fsum((x-y)**2 for x,y in zip(pred,exact)))
                        lost += not any(pred) and fsum(x*x for x in exact)>1e-24
            assert len(errors)==5248
            rms = sqrt(fsum(errors)/5248)
            assert f'{arm} {frost} {name} {rms:.9f} {sqrt(max(errors)):.9f} {lost}' in lines
    print('PASS scalar replay of all twelve rounded panel summaries')


if __name__ == '__main__':
    main()
