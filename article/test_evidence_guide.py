"""Read the original CPU reports to check the five-section evidence guide."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    return [x.split() for x in (HERE.parent/name).read_text(encoding='utf8').splitlines()]


def one(table,*keys):
    value, = [r[len(keys):] for r in table if tuple(r[:len(keys)])==keys]
    return value


def facts():
    yield '**synthetic references**'
    yield 'None establishes what a player can see.'
    w = rows('penalties/weather.txt')
    count,_,*folds = one(w,'pairs')
    assert int(count)==sum(map(int,folds[:4]))
    yield f'[{count} previously examined storm pairs]'
    changes = []
    for channel in ('ice','rough','normal'):
        x,y = [D(one(w,'modes',method,channel)[-1]) for method in ('main','both')]
        changes.append(100*(y/x-1))
    i,r,n = changes
    assert i<0<r and n>0
    yield f'reduced thickness drift by {-i:.1f}%'
    yield f'roughness rose by {r:.1f}% and drift in normals rose by {n:.1f}%'
    a,b = [D(one(w,'errors',method,'average')[3]) for method in ('both','coarse')]
    yield f'{a/b:.2f} times the uncorrected solver’s mean absolute error'
    deletion = rows('deletion/overlap.txt')
    examples,kept,others,remaining = map(int,one(deletion,'byte','full')[:4])
    assert examples+kept+others+remaining==int(count)
    fixed = list(map(int,one(deletion,'byte','fixed')[:4]))
    assert fixed==[0,examples+kept,0,others+remaining]
    total = examples+others
    assert int(one(rows('deletion/summary.txt'),'byte','full')[0])==int(count)-total
    yield f'Only {examples+kept} of {count} pairs showed all three drift changes together'
    yield 'survived every single-pair deletion from scoring alone'
    yield f'at least one shading comparison reversed in {total} of {count} deletions'

    dev = rows('development/results.txt')
    storms = dev[dev.index(['Development'])+1][0]
    yield f'[{storms} development storms]'
    def continuous(condition):
        block = dev[dev.index([condition]):]
        block = block[block.index(['Continuous'])+1:block.index(['Two','seconds'])]
        return [list(map(D,one(block,m,'4096')[:2])) for m in ('last','history')]
    assert continuous('Calm')[0]==continuous('Calm')[1]
    yield 'tied in calm air'
    yield '4,096 possible exposures and the continuous reference'
    (a,b),(c,d) = continuous('Wind')
    assert a>c and b>d
    yield f'final thickness by {100*(1-c/a):.2f}%'
    yield f'weather-order difference by {100*(1-d/b):.2f}%'
    shared = 1-(b-d)/(2*(a-c))
    lo,hi = map(D,one(rows('development/interpretation.txt'),'Wind','Continuous')[-2:])
    assert lo<shared<hi
    yield f'About {100*shared:.0f}% of the reduction'

    nights = rows('chronology/results.txt')
    results = []
    for method,title in (('WeatherFlag','Without'),('Combined','With')):
        pos,neg,other = [list(map(int,one(nights,'class','2',method,c)[:3]))
                         for c in ('positive','negative','unresolved')]
        nr = sum(pos)+sum(neg)
        nt = nr+sum(other)
        score = one(nights,'overall','2',method)
        balanced = (D(pos[0])/sum(pos)+D(neg[1])/sum(neg))/2
        assert abs(balanced-D(score[-1]))<D('1e-10')
        yield f'| {title} the reading | {pos[0]+neg[1]} of {nr} | {100*balanced:.2f}% |'
        results.append((pos,neg,nr,nt,D(score[2])))
    (p,q,n1,t1,e1),(r,s,n2,t2,e2) = results
    assert (n1,t1,sum(p),sum(q))==(n2,t2,sum(r),sum(s)) and p[0]==sum(p) and q[1]==0
    yield f'[{t1} windshield nights]'
    yield f'from {e1:.4f} to {e2:.4f}'
    yield f'{n1} nights with a resolved sign, it recovered {s[1]} negative signs and lost {p[0]-r[0]} positive ones'
    yield f'Only {sum(q)} resolved nights had a negative sign'
    yield 'A zero prediction counts as a miss'
    yield f'All {t1} nights contributed'

    shift = rows('shift/results.txt')
    assert shift[0][9:12]==['low25','high25','sign25']
    for channel in ('normal','rough'):
        for model in ('neural','table'):
            row = one(shift,'8',channel,model,'omitted','common')
            assert D(row[5])<0 and row[6]=='first'
        row = one(shift,'8',channel,'neural','table','common')
        assert D(row[4])<0<D(row[5]) and row[6]=='both_signs'
    yield 'lower mean squared error in the stamp response'
    yield f'{15*11} interior sites when the reference moved by up to {10/4} mm per axis'
    yield 'same translation to both branches and both methods'
    yield 'ordering of the two materials depended on that translation'

    ranges = rows('contact/admissible.txt')
    analytic = rows('contact/continuation.txt')
    network = rows('contact/transfer_summary.txt')
    feasible = set()
    for i in range(-6,7):
        feasible.add(one(ranges,'case','1',str(i),'levels')[0])
        assert one(analytic,'Dry','1',str(i),'levels')[-1]=='larger'
        record = one(network,'Case','neural',str(i))
        two_lo,two_hi,_,one_lo,one_hi = map(D,record[1:6])
        assert two_lo-one_hi>D('1e-9') and two_hi-one_lo<D('1e-6')
        assert record[-1]=='loss'
    assert len(feasible)==4
    yield 'analytic material and increased it with the neural material at all 13 primary probe positions'
    yield 'four distinct sets of histories'
    yield 'below one millionth in RMS vector distance'
    yield 'analytic material as the reference in both comparisons'
    yield 'Keep independent observations'
    yield f'{320-214} bytes smaller than an individually padded BC5 rectangle'
    yield 'only seven bytes smaller than the average in a tightly packed atlas'


    key = ('2','neural','121')
    flat = D(one(rows('memory/directional.txt'),*key)[0])*10**6
    site = D(one(rows('memory/site.txt'),*key)[4])*10**6
    lo,hi = [D(x)*10**6 for x in one(rows('memory/bend.txt'),*key)[-2:]]
    assert site<0<lo<=hi<flat
    yield f'| {flat:.3f} |'
    yield f'| −{-site:.3f} |'
    yield f'| {lo.quantize(D(".001"),rounding="ROUND_FLOOR")} to {hi.quantize(D(".001"),rounding="ROUND_CEILING")} |'


    lamp = ('2','neural','90','121')
    arc = one(rows('memory/arc.txt'),*lamp)
    minimum,angle,mean,decision = one(rows('memory/worst_lamp.txt'),*lamp)
    clamped,linear = map(D,arc[2:4])
    assert abs(clamped-D(mean))<D('1e-12')
    assert decision=='positive' and 0<D(minimum)<clamped<linear
    assert -20<D(angle)<0
    yield f'falls from {linear*10**6:.3f} to {clamped*10**6:.3f} millionths'
    yield f'{D(minimum)*10**6:.3f} millionths near −{-D(angle):.3f}°'


def verify(text,tokens):
    for claim in tokens:
        assert text.count(claim)==1, claim
    for i in range(1,6):
        assert text.count(f'§3.{i}.')==1


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    guide = (HERE/'Evidence.md').read_text(encoding='utf8')
    tokens = list(facts())
    verify(guide,tokens)
    for claim in tokens:
        try:
            verify(guide.replace(claim,'?'),tokens)
        except AssertionError:
            continue
        raise AssertionError(claim)
    print('PASS five evidence sections and',len(tokens),'altered claims')
