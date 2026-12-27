"""Retrospective bounds from existing lighting aggregates, with no refitting."""
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ERROR = Q(224,2**80)
LO,HI = Q('0.0011245583'),Q('0.0011245584')
WITNESS = (Q(-327,1000),Q(455,1000))
TRIAL = Q(1,1000)
FULL = Q(1,164)


def mix(full,omit,p):
    if not 0<=p<=FULL:
        raise ValueError('outside convex interpolation')
    return tuple(164*p*a+(1-164*p)*b for a,b in zip(full,omit,strict=True))


def projected(form,point):
    x,y = point
    assert x*x+y*y<=1
    a,b,c,d,e,f = form
    return (a*x*x+2*b*x*y+c*y*y+2*d*x+2*e*y+f)/(1+x*x+y*y)


def positive(form):
    # Subtract the uniform allowance before a rational LDL factorization.
    a,b,c,d,e,f = form
    a,c,f = a-ERROR,c-ERROR,f-ERROR
    if a<=0:
        return False
    h = c-b*b/a
    return h>0 and f-d*d/a-(e-b*d/a)**2/h>0


def matrices():
    result = {}
    for line in (ROOT/'fixed.txt').read_text().splitlines():
        fields = line.split()
        if fields[0]=='case':
            _,channel,group,n,_ = fields
            assert (group,n) in [('all','164'),('omit30','163')]
        elif fields[0]=='matrix':
            key = channel,group,fields[1]
            assert len(fields)==8 and key not in result
            result[key]=tuple(map(Q,fields[2:]))
    assert len(result)==8
    return result


def lamps():
    result = {}
    for line in (ROOT/'lamp.txt').read_text().splitlines():
        fields = line.split()
        if len(fields)==7 and fields[3] in ('main','both'):
            key = tuple(fields[:4])
            assert key not in result
            result[key]=Q(fields[-1])
    assert len(result)==16
    return result


def squared(rows,path,kind,arm,side,p):
    assert 0<=p<=FULL
    # All values here are under 0.0001, exported with 13 significant digits.
    levels = []
    for group in ('all','omit30'):
        x = rows[path,group,kind,arm]
        assert 0<x<Q('0.0001')
        levels.append((x+side*Q(5,10**18))**2)
    a,b = levels
    return (a*164-b*163)*p + (1-p)*b


def gap(rows,path,kind,side,p):
    return squared(rows,path,kind,'both',side,p)-squared(rows,path,kind,'main',-side,p)


def pair_bounds(rows,path,kind,arm):
    # Subtraction reverses the endpoints of the omission interval.
    a,b = [rows[path,group,kind,arm] for group in ('all','omit30')]
    error = Q(5,10**18)
    assert error<min(a,b)<=max(a,b)<Q('0.0001')-error
    return tuple(164*(a+s*error)**2-163*(b-s*error)**2 for s in (-1,1))


def run():
    note = (ROOT/'CapArea.md').read_text()
    article = (ROOT.parent/'article/ShortPaper.md').read_text()
    assert '0.10% of the total weight' in article
    assert '0.079860% and 0.079861%' in note
    assert '0.11245583%' in note and '0.11245584%' in note
    forms = matrices()
    rows = lamps()
    assert positive((1,0,1,0,0,1))
    assert not positive((1,1,1,0,0,1))
    assert not positive((1,0,1,0,0,ERROR))
    for path,tag in enumerate(('projection','bisectors')):
        for kind in ('byte','continuous'):
            a,b = [forms[kind,g,str(path)] for g in ('all','omit30')]
            assert positive(a)
            values = ('226.756','226.756') if kind=='byte' else ('139.184','180.859')
            assert ' and '.join(values) in note
            for arm,v in zip(('main','both'),values):
                lower,upper = pair_bounds(rows,tag,kind,arm)
                assert (Q(v)-Q('.0005'))**2<lower*10**12<upper*10**12<(Q(v)+Q('.0005'))**2
            if kind=='byte':
                assert positive(b)
                assert all(164*x==163*y for x,y in zip(a,b))
                continue
            assert positive(mix(a,b,HI))
            for p in (0,LO):
                assert projected(mix(a,b,p),WITNESS)<-ERROR
            assert min(a[-1],b[-1])>ERROR
            # The direction of the endpoint difference is independent of p.
            assert projected(a,WITNESS)>0>projected(b,WITNESS)
            for p in (0,TRIAL,LO,HI,FULL):
                q = projected(mix(a,b,p),WITNESS)
                assert q==164*p*projected(a,WITNESS)+(1-164*p)*projected(b,WITNESS)
            for side in (-1,1):
                left = gap(rows,tag,kind,side,0)
                right = gap(rows,tag,kind,side,FULL)
                assert left<0<right
                root = -left*FULL/(right-left)
                assert Q('.00079860')<root<Q('.00079861')
            # Squared gap exceeds the published 1e-10 RMS margin times
            # the sum of the RMS scores, bounded above by 2e-4.
            assert gap(rows,tag,kind,-1,TRIAL)>Q(2,10**14)
            for result,t in ((projected(mix(a,b,TRIAL),WITNESS),Q('-.246703')),
                             (mix(a,b,TRIAL)[-1],Q('.163358'))):
                assert abs(result*10**12-t)+ERROR*10**12<Q('0.0000005')
    print('PASS both paths, byte identity, continuous pair weights, hemisphere rounding and high-lamp certificates')


if __name__=='__main__':
    run()
