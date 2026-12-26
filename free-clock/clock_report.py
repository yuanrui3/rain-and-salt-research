"""Print branch-specific and common guarantees without treating prefixes as optima."""
from decimal import Decimal as D,localcontext


def enclosure(lo,hi):
    with localcontext() as ctx:
        ctx.prec = 80
        def dec(x):
            return x if isinstance(x,D) else D(x.numerator)/x.denominator
        a,b = dec(lo),dec(hi)
        assert a<=b and b-a<D('1e-14')
        return f'{(a+b)/2:.12f}'


def report(counts,peaks,budget):
    out = ['# A return at any time during two hours','',
           'The [continuous-clock protocol](Plan.md) requires at most one material change between endpoints at every real return time, including the horizon. Individual designs know the future. All uses the same saved record regardless of forecast.','',
           '| Air (°C) | Decision | Minimum records | Shared bytes |',
           '| --- | --- | --- | --- |']
    controls = []
    for key in (2,3,4,'All'):
        name = -key if key!='All' else key
        status,n,first,blocked = counts[key]
        if status=='fits':
            assert 1<=n<=budget and blocked is None
            size,amount = f'{4*(n-1):,}',f'{n:,}'
        elif status=='over budget':
            assert n==budget and blocked is None
            size,amount = '—',f'> {budget:,}'
        else:
            assert status=='blocked cell' and blocked is not None
            size,amount = '—','Impossible'
        out.append(f'| {name} | {status} | {amount} | {size} |')
        for kind,v in [('First limit',first),('Blocked cell',blocked)]:
            if v is None:
                continue
            m,j,x,y,l,h = v
            controls.append(f'| {name} | {kind} | {-m} | {j} | {x} | {y} | {enclosure(l,h)} |')
    out.extend(['','The stored liquid code costs two bytes. The size excludes implicit endpoints, code and alignment. A blocked cell rejects this condition. Other decoders may still work.',
                '', '## Limits on extending a record','',
                '| Design | Witness | Air (°C) | Pair | Start index | Rejected index | Time (s) |',
                '| --- | --- | --- | --- | --- | --- | --- |',*controls,
                '', 'Pair is the zero-based index of the earlier effective event. Time is when the later event first appears at the left endpoint. Indices use a denominator of 2³²−1.','',
                '## Largest two-target radii','',
                '| Channel | Air (°C) | Radius | Age (s) | Site | Before | After |',
                '| --- | --- | --- | --- | --- | --- | --- |'])
    for c,channel in enumerate(('Normal chord','Roughness')):
        winner = max((2,3,4),key=lambda m:peaks[m][c][0][0])
        for m,label in [(2,-2),(3,-3),(4,-4),(winner,f'All (−{winner})')]:
            w,age,check = peaks[m][c]
            value,j,site,a,b = w
            def pair(x):
                return '('+','.join(map(str,x))+')'
            out.append(f'| {channel} | {label} | {value:.12f} | {enclosure(*age)} | {site} | {pair(a)} | {pair(b)} |')
    message = ('The common design attains these pooled radii within the stated budget.'
               if counts['All'][0]=='fits' else
               'These are lower bounds. Attainability within the common budget remains unresolved.')
    return '\n'.join(out+['',message+' Times are rounded. The synthetic display has no guaranteed single physical history for subsequent actions.'])
