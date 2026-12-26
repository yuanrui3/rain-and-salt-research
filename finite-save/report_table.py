"""Deterministic rendering of the finite layout comparison."""
from lengths import outward
from layout import packed_bytes


def table(names,rows):
    def line(items):
        assert len(names)==len(items)
        return '| '+' | '.join(map(str,items))+' |'
    return '\n'.join([line(names),line(['---']*len(names)),*map(line,rows)])


def label(edge,center):
    if edge is None and center is None:
        return 'Ideal'
    if edge is None:
        return f'Heats {center}'
    if center is None:
        return f'Edges {edge}'
    assert edge==center
    return f'Both {edge}'


def span(pair):
    lo,hi = outward(pair)
    return lo if lo==hi else f'[{lo}, {hi}]'


def render(results,n):
    rows = []
    witnesses = []
    shading = []
    passing = []
    for key,(counts,branches,union) in results.items():
        e,c = key
        name = label(e,c)
        empty,unique = counts
        assert 0<=empty<n and 1<=unique<=n-empty
        assert len(branches)==3
        worst = max(row[0][0] for row in branches)
        both = e is not None and c is not None
        size = packed_bytes(n,e) if both else ''
        if both and worst<=2:
            passing.append((size,e))
        point = any(row[1] for row in branches)
        assert (worst>2)==(point or any(row[2] for row in branches))
        assert 0<=union[0]<=union[1]<=1
        rows.append([name,size,empty,unique,worst,'yes' if point else 'no',span(union)])
        for m,(best,zero,failed,length,peaks) in enumerate(branches,2):
            count,ordinal,code,x = best
            assert 0<=code<n and 0<=x<=1 and (x==0)==(ordinal==0)
            assert (count>2)==(zero or bool(failed))
            assert 0<=length[0]<=length[1]<=union[1]
            witnesses.append([name,-m,count,ordinal,code,str(x),'yes' if zero else 'no',span(length)])
            shading.append([name,-m,*[f'{v:.12f}' for v in peaks]])
        shading.append([name,'All',*[f'{max(row[4][k] for row in branches):.12f}' for k in range(2)]])
    if passing:
        cost,p = min(passing)
        smallest = min(k for _,k in passing)
        answer = (f'The smallest passing precision was {smallest} bits. '
                  f'The smallest passing packed table used {cost:,} bytes at {p} bits.')
    else:
        answer = 'None of the fully rounded tables achieved the two-observation guarantee.'
    sections = ['# Finite storage of a shared heat table',answer,
                f'The [protocol](Plan.md) keeps the {n:,} records fixed. In the Edges control only endpoints are rounded. In Heats only reconstructions are rounded. Both rounds the two columns together. The suffix gives bits per value. Only fully rounded tables have a finite storage charge here. The per-cell save still takes two bytes.',
                'Failure means more than two mismatches among 721 observations. Length is the uniform heat measure of failure in any of the three forecasts. The zero-heat column records any failure at zero, including an isolated point. Empty records remain in storage. Distinct heats count only reachable reconstructions.',
                table(['Table','Bytes','Empty','Distinct heats','Worst','Fails at zero','Failure length'],rows),
                '## First maximizing segment in each forecast',
                'Segment and record numbers start at zero. Heat is an exact witness within the indicated segment. Segment zero contains only zero. Length bounds are rounded outward.',
                table(['Table','°C','Worst','Segment','Record','Heat','Fails at zero','Failure length'],witnesses),
                '## Registered shading maxima',
                'Each channel is maximized separately across the 16 sites, observations and initial heats. The rows marked All also maximize over forecasts. Neither the heat lengths nor these numerical differences measure what players see or how often it occurs.',
                table(['Table','°C','Normal chord','Absolute roughness error'],shading),
                'The comparison evaluates rounding one fixed design. It does not establish a minimum for designs optimized on the storage grid.']
    return '\n\n'.join(sections)
