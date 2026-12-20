"""Cross-view report integrity, threshold edges and independent classifications."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product

from measure_pairs import HERE, CUTS, decision, strongest, independent, percent, read, summarize
from bound import S, terms, envelope


def red_witness(text):
    i,j = (45,0),(70,60)
    a,f = terms(i)
    b,g = terms(j)
    assert f[1]<g[0]
    # Bound each cell without any rounded division. The B ratio decreases,
    # the C ratio increases. Use the left endpoint for B and right for C.
    for k in range(2048):
        assert 1000*b[k][1]**2*b[k+1][3] < 966*a[k][0]**2*a[k+1][2]
    assert envelope(i,j)==(S,S)
    rows = read(text)
    for s,ratio in zip(('S1','S2','S3'),('1.157151','1.150149','1.137369')):
        n,old,lo,hi,*pair = rows[s,700]
        assert pair==[*i,*j] and lo==hi and lo>F(5,100)
        assert old.decimal()<D('0.01')
        assert f'{float((1+lo)/(1-lo)):.6f}'==ratio
    for w,total in [(700,(3,3,3)),(900,(3,3,3)),(1300,(3,1,0)),(1500,(3,3,2))]:
        selected = [(row[2],row[3]) for (_,band),row in rows.items() if band==w]
        for threshold,num in zip(CUTS,total):
            assert sum(lo>threshold for lo,hi in selected)==num
            assert all(not (lo<=threshold<hi) for lo,hi in selected)


def synthetic():
    step = F(1,10**27)
    for t in CUTS:
        assert decision(t-step,t,t)=='open'
        assert decision(t,t+step,t)=='unresolved'
        assert decision(t+step,t+step,t)=='exclude'
    assert percent(F(1,3),False)=='33.333333' and percent(F(1,3),True)=='33.333334'
    data = {(70,120):F(1),(60,150):F(1),(45,0):F(1)}
    assert strongest(data)==(6,0,0,(45,0),(60,150))
    data[60,150] = F(10**12)
    result = strongest(data)
    independent(data,result)
    assert result[1]>F(5,100)
    assert result==strongest({k:v*F(1,10**49) for k,v in data.items()})
    try:
        strongest({(60,0):F(1),(60,30):F(2)})
    except ValueError:
        pass
    else:
        raise AssertionError('accepted within-sweep comparison')


def verify(text,table):
    assert summarize(text)==table
    report = table.splitlines()
    assert len(report)==32
    keys = list(product(('S1','S2','S3'),('700','900','1300','1500')))
    missing = [f'{s} {w} {v} 0' for s,w in keys for v in (30,45) if v==30 or int(w)>900]
    assert report[14:]==missing and len(missing)==18
    for key,raw,summary in zip(keys,text.splitlines()[1:],report[1:13]):
        s,w,n,a,b,u,p,v,q = raw.split()
        assert (s,w)==key and int(n)==(294 if int(w)<1000 else 98)
        fields = summary.split()
        assert fields[:3]==[s,w,n] and fields[6:8]==[u+':'+p,v+':'+q]
        lo,hi = [D(t.numerator)*100/D(t.denominator) for t in map(F,(a,b))]
        assert D(0)<=lo-D(fields[4])<D('0.000001')
        assert D(0)<=D(fields[5])-hi<D('0.000001')
        for threshold,flag in zip((1,2,5),fields[8:]):
            expected = 'open' if hi<=threshold else 'exclude' if lo>threshold else 'unresolved'
            assert flag==expected


def reject(text):
    lines = text.splitlines()
    for bad in (lines[2],lines[1]+' extra','S1 700 293 0 0 45 0 60 0',
                'S1 700 294 1/2 1/3 45 0 60 0','S1 700 294 0 1 45 0 60 0',
                'S1 700 294 0 0 45 0 45 30','S1 700 294 0 0 30 0 45 0',
                'S1 700 294 0 0 45 0 60 32'):
        try:
            read('\n'.join(lines[:1]+[bad]+lines[2:]))
        except (AssertionError,ValueError):
            continue
        raise AssertionError('accepted damaged report')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    synthetic()
    text = (HERE/'bounds.txt').read_text()
    with localcontext() as ctx:
        ctx.prec = 80
        verify(text,(HERE/'counts.txt').read_text())
        red_witness(text)
    reject(text)
    print('PASS synthetic controls, directed rounding, 12 groups and eight damaged records')
