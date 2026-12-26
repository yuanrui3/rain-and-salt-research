"""Compare the endpoint and common-heat decoder classes without conflating them."""
from display_peak import conclusion


def report(design,peaks,common):
    status,detail = design
    fits = status=='fits'
    lines = ['# Endpoint replay on a fixed grid','',
             'The [protocol](Plan.md) asks whether two replays can attain a grid lower bound when the display need not come from a single heat.','']
    if fits:
        n,size,maxima = detail
        assert size==4*(n-1) and n<=45247
        lines += [f'The no-repeat condition needs {n:,} records. The packed internal boundaries use {size:,} shared bytes, {245780-size:,} fewer than the single-heat table. Both use two bytes per saved liquid state. This design needs two replays.',
                  '', 'The maximum changed coordinates in one record are '+', '.join(
                      f'{maxima[m]:,} at −{m} °C' for m in (2,3,4))+'.']
    elif status=='capacity':
        assert detail>45247
        lines.append(f'The no-repeat condition needs {detail:,} records, exceeding 45,247. No endpoint table was evaluated.')
    else:
        assert status=='collision'
        l,h,j,i,(m,k) = detail
        assert l>h
        lines.append(f'At −{m} °C and {10*k} seconds, joint cuts {j} and {i} require a split from {l} through {h}. The interval is empty. No endpoint table was evaluated.')
    lines += ['','| Channel | Air (°C) | Grid radius | Display | Reachable | Single heat | Comparison |',
              '| --- | --- | --- | --- | --- | --- | --- |']
    witnesses = []
    for c,name in enumerate(('Normal chord','Roughness')):
        rows = []
        for m in (2,3,4):
            witness,error = peaks[m,c]
            radius,i,k,site,a,b = witness
            _,lower,upper,_ = common[m,c]
            rows.append((radius,error,lower[0],upper[0]))
            pair = lambda x:'('+','.join(map(str,x))+')'
            witnesses.append(f'| {name} | -{m} | {i} | {k*10} | {site} | {pair(a)} | {pair(b)} |')
        rows.append(tuple(map(max,zip(*rows,strict=True))))
        for temp,(r,e,l,u) in zip((-2,-3,-4,'All'),rows,strict=True):
            assert r<=u+1e-12
            displayed = f'{e:.12f}' if fits else '—'
            verdict = conclusion(e,l,u) if fits else 'Untested'
            lines.append(f'| {name} | {temp} | {r:.12f} | {displayed} | {l:.12f} | {u:.12f} | {verdict} |')
    return '\n'.join(lines+['',
        'All takes each maximum separately. Reachable and Single heat are the lower bound and measured error from the [one-heat study](../shading-floor/Results.md). Only a gap above 10⁻¹² counts as strict.','',
        '## First maximizing grid witnesses','',
        '| Channel | Air (°C) | Branch cut | Time (s) | Site | Lower heat | Higher heat |',
        '| --- | --- | --- | --- | --- | --- | --- |',*witnesses,'',
        'The last two columns are canonical byte pairs at lower and higher initial heat. Indices begin at zero. These synthetic results do not establish a physical history for new actions, visual detectability or game performance.'])
