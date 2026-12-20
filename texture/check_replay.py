"""Read the printed comparison independently, including phase and pooled decisions."""
from pathlib import Path
from math import fsum,isfinite
from itertools import product

TILES = [str(i) for i in range(72814,72822)]
METHODS = ['full','direct','anchored','centred','offset','uncompressed']
COMPARISONS = list(product(('2','10'),('normal','roughness')))
EPS = 1e-12


def near(a,b):
    assert len(a)==len(b) and all(abs(x-y)<=EPS for x,y in zip(a,b))


def parse(lines):
    stream = iter(lines)
    assert next(stream)=='step channel tile method E I C'
    summary = []
    for step,kind in COMPARISONS:
        scores = {}
        for method in METHODS+['difference']:
            for tile in TILES+['mean']:
                row = next(stream).split()
                assert row[:4]==[step,kind,tile,method] and len(row)==7
                vals = tuple(map(float,row[4:]))
                assert all(map(isfinite,vals))
                e,i,c = vals
                near([4*e+c],[i])
                if method=='difference':
                    near(vals,[p-q for p,q in zip(scores['offset',tile],scores['full',tile])])
                else:
                    assert min(e,i)>=0 and i<=16*e+EPS
                if tile=='mean':
                    near(vals,[fsum(scores[method,t][k] for t in TILES)/8 for k in range(3)])
                scores[method,tile] = vals
        tags = {t:(scores['difference',t][0]>EPS,scores['difference',t][1]<-EPS)
                for t in TILES+['mean']}
        higher = sum(tags[t][0] for t in TILES)
        lower = sum(tags[t][1] for t in TILES)
        joint = sum(all(tags[t]) for t in TILES)
        verdict = 'reversal' if joint>=7 and all(tags['mean']) else 'no_reversal'
        assert next(stream)==f'counts {step} {kind} {higher} {lower} {joint} {verdict}'
        summary.append((step,kind,*scores['difference','mean'],higher,lower,joint,verdict))
    assert next(stream)=='step tile method outside_disk clamped_roughness'
    totals = [0,0]
    for step,tile,name in product(('2','10'),TILES,sorted(METHODS)):
        row = next(stream).split()
        assert len(row)==5 and row[:3]==[step,tile,name]
        for j in range(2):
            count = int(row[3+j])
            assert 0<=count<=512*4*64
            totals[j] += count
    assert not list(stream)
    return summary,totals


def check(lines):
    summary,totals = parse(lines)
    for token,col,value in [('2 normal 72814 full ',4,'-0.25'),
                            ('2 normal 72814 direct ',2,'72815'),
                            ('2 normal mean difference ',6,'11'),
                            ('counts 2 normal ',5,'-1'),
                            ('10 72821 uncompressed ',4,'131073')]:
        copy = list(lines)
        pos = next(j for j,line in enumerate(copy) if line.startswith(token))
        row = copy[pos].split()
        row[col] = value
        copy[pos] = ' '.join(row)
        try:
            parse(copy)
        except AssertionError:
            continue
        raise AssertionError('missed a damaged record')
    return summary,totals


def table(summary):
    for step,kind,e,i,c,high,low,joint,result in summary:
        yield (f'| {step} | {kind} | {e:+.6e} | {i:+.6e} | {c:+.6e} | '
               f'{high} | {low} | {joint} | {result.replace("_"," ")} |')


if __name__=='__main__':
    root = Path(__file__).parent
    summary,totals = check((root/'replay.txt').read_text().splitlines())
    text = (root/'InteractionResults.md').read_text().splitlines()
    assert [s for s in text if s.startswith(('| 2 |','| 10 |'))]==list(table(summary))
    assert totals==[0,0]
    assert summary[0][5:]==(7,6,5,'no_reversal')
    rows = [line.split() for line in (root/'replay.txt').read_text().splitlines()]
    paired = {r[2]:(float(r[4]),float(r[5])) for r in rows
              if r[:2]==['2','normal'] and r[3]=='difference' and r[2] in TILES}
    assert set(paired)==set(TILES)
    assert {t for t,(e,i) in paired.items() if e>EPS and i>EPS}=={'72814','72817'}
    assert {t for t,(e,i) in paired.items() if e<-EPS and i<-EPS}=={'72820'}
    for name in ['full','offset']:
        r = next(r for r in rows if r[:4]==['2','normal','mean',name])
        assert all(format(float(x)*1e6,'.4f') in ' '.join(text) for x in r[4:6])
    for row in table(summary):
        print(row)
    print('repair_counts',*totals)
