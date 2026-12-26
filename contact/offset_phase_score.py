"""Shared threshold sensitivity. Integrate exact rational lengths."""
from contextlib import redirect_stdout
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from io import StringIO
from pathlib import Path
import numpy as np
import offset_material_score as continuous
import offset_codes_score as stored
from offset_codes import categories, effect, encode
from offset_phase import sweep, intersection


def scaled(fields):
    out = np.empty(fields.shape,dtype=object)
    for idx,x in np.ndenumerate(fields):
        q = Q(float(x))
        out[idx] = 255*q if idx[-1]==3 else 255*(q+1)/2
    return out


def rebuild(fields):
    # Recover the floor and switch index directly from each binary64 ratio.
    base = np.empty(fields.shape,dtype=np.int64)
    switches = []
    for idx,x in np.ndenumerate(fields):
        a,b = float(x).as_integer_ratio()
        if idx[-1]!=3:
            a,b = a+b,2*b
        base[idx],r = divmod(255*a,b)
        switches.append(Q(b-r,b))
    points = sorted(set(switches)|{Q(0),Q(1)})
    rank = {v:i for i,v in enumerate(points)}
    indices = np.array([rank[v] for v in switches]).reshape(fields.shape)
    return base,indices,points


def profile(fields,mask,linear):
    values = scaled(fields)
    base,indices,points = rebuild(fields)
    half = effect(encode(fields))
    spans = []
    for k,(left,right,delta) in enumerate(sweep(values)):
        assert (left,right)==(points[k],points[k+1]) and left<right
        codes = base+(indices<=k)
        direct = (codes[1,1]-codes[0,1])-(codes[1,0]-codes[0,0])
        assert np.array_equal(delta,direct) and not delta[~mask].any()
        if linear:
            assert not delta[:,:3].any() and np.abs(delta[:,3]).max()<=1
        counts = categories(delta,mask)
        labels = (direct[mask,3]!=0).astype(int)+2*(direct[mask,:3]!=0).any(axis=1)
        assert tuple(np.bincount(labels,minlength=4)[[1,2,3,0]])==counts
        if left<=Q(1,2)<right:
            assert np.array_equal(delta,half)
        spans.append((left,right,counts[2]))
    assert len(spans)==len(points)-1 and sum(r-l for l,r,_ in spans)==1
    return spans,values


def at(values,t,mask):
    codes = np.array([int(v+t) for v in values.flat]).reshape(values.shape)
    return categories(effect(codes),mask)[2]


def measure(spans):
    js = [n for l,r,n in spans]
    half, = [n for l,r,n in spans if l<=Q(1,2)<r]
    fraction = sum((r-l for l,r,n in spans if n>=37),Q(0))
    return min(js),max(js),half,fraction


def collect():
    prior = stored.collect()
    out = StringIO()
    with redirect_stdout(out):
        stored.report(prior)
    assert out.getvalue()==Path(__file__).with_name('OffsetCodesResults.md').read_text()
    inputs = {}
    def save(order,name,z,a,b,mask,subgroup):
        inputs[order,name] = (a,b,mask)
    continuous.collect(save)
    result = {}
    for i,evaluator in enumerate(('Primary','Independent')):
        for name in ('neural','analytic','linear'):
            profiles,values,stats = [],[],[]
            for order in ('stamp first','wash first'):
                a,b,mask = inputs[order,name]
                spans,v = profile((a,b)[i],mask,name=='linear')
                profiles.append(spans)
                values.append(v)
                stats.append(measure(spans))
                assert stats[-1][2]==prior[order,name][i][0][0][2]
            joint,fail = intersection(*profiles)
            assert max(0,stats[0][3]+stats[1][3]-1)<=joint<=min(s[3] for s in stats)
            if name=='neural' and fail:
                l,r = fail
                for t in (l,(l+r)/2):
                    observed = [at(v,t,mask) for v in values]
                    expected = [next(n for a,b,n in spans if a<=t<b) for spans in profiles]
                    assert observed==expected and min(observed)<37
            result[evaluator,name] = stats,joint,fail
    return result


def decimal(q):
    with localcontext() as ctx:
        ctx.prec = 100
        return f'{Decimal(q.numerator)/Decimal(q.denominator):.8f}'


def report(rows):
    print('# Sensitivity to a shared rounding threshold\n')
    print('The [protocol](OffsetPhasePlan.md) varies one threshold across both orders. '
          'J counts sites with changes in both stored contrasts out of 73. '
          'Passing means J ≥ 37. Fractions measure interval length.\n')
    print('| Evaluator | Material | Order | Minimum J | Maximum J | J at half | Passing fraction | Both orders |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for (evaluator,name),(stats,joint,fail) in rows.items():
        for order,(lo,hi,half,p) in zip(('stamp first','wash first'),stats,strict=True):
            print(f'| {evaluator} | {name} | {order} | {lo} | {hi} | {half} | {decimal(p)} | {decimal(joint)} |')
    for evaluator in ('Primary','Independent'):
        _,joint,fail = rows[evaluator,'neural']
        verdict = 'met' if joint>=Q(9,10) else 'missed'
        interval = f'[{fail[0]}, {fail[1]})' if fail else 'none'
        print(f'\n{evaluator} neural evaluation {verdict} the 90% criterion. '
              f'First failing interval (left included, right excluded) is {interval}.')
    print('\nInterval endpoints depend on the evaluated binary64 values. '
          'These lengths do not estimate hardware frequencies or visibility. '
          'Run `python contact/offset_phase_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
