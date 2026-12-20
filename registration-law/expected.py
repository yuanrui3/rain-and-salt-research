"""Compare the four expected loss differences under each common shift law."""
from fractions import Fraction as Q
from pathlib import Path

from calibrate import controls
from check_laws import check
from quadrature import FIRST, comparison

ENDPOINTS = ('rough8','normal8','rough12','normal12')


def restored():
    fields,_,_ = controls()
    text = Path(__file__).with_name('results.txt').read_text('ascii')
    check(text,fields,128)
    # controls loads and verifies the original scorer. Reconstruct its unit
    # for each endpoint explicitly rather than assuming a common scale.
    import study
    from corners import UNIT, geometry
    if (study.LIVE!=(8,12) or geometry.SITES!=165 or
            tuple(ch for ch,_ in study.CHANNELS)!=('rough','normal')):
        raise ValueError('unexpected endpoint order or size')
    fit = study.compare.trial.fit(*study.compare.trial.training())
    grids = []
    for t in study.LIVE:
        original = study.originals(t,fit)
        for _,subset in study.CHANNELS:
            exact,den = study.corners(*(original[k][...,subset]
                                        for k in ('neural','table','target')))
            if exact!=fields[len(grids)] or den!=16*165*UNIT**2:
                raise ArithmeticError('changed grid or unit')
            grids.append({k:Q(v,den) for k,v in exact.items()})
    return grids,text


def pairings(text):
    laws,bands = {},{}
    for line in text.splitlines()[13:]:
        event,n,family,direction,a,b,perm = line.split()
        key = '.'.join((event,family,direction))
        laws[key] = int(n),tuple(map(int,perm.split(','))),family=='fair_signs'
        bands[key] = Q(a),Q(b)
    required = {'.'.join((e,f,d)) for e in ('neural','table')
                for f in ('any','fair_signs') for d in ('low','high')}
    if set(laws)!=required:
        raise ValueError('missing pairing')
    return laws,bands


def winner(values):
    return 'neural' if max(values)<0 else 'table' if min(values)>0 else 'neither'


def report(grids,text):
    laws,bands = pairings(text)
    if len(grids)!=4:
        raise ValueError('missing endpoint')
    rows = [comparison(g,laws) for g in grids]
    output = ['law '+' '.join(ENDPOINTS)+' all_four event_lo event_hi']
    for name in (*FIRST,*laws):
        values = [est[name] for est,_ in rows]
        band = bands.get(name,('-','-'))
        output.append(' '.join(map(str,(name,*values,winner(values),*band))))
    output.append('endpoint fair_min fair_max fair_status radius_squared unrestricted')
    for endpoint,(_,detail) in zip(ENDPOINTS,rows,strict=True):
        output.append(' '.join(map(str,(endpoint,*detail))))
    return '\n'.join(output)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(*restored()))
