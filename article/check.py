"""Check named article claims against published rows. No model or network calls."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def need(ok, label):
    if not ok:
        raise ValueError(label)


def rows(path):
    return [line.split() for line in (ROOT/path).read_text(encoding='utf8').splitlines()]


def one(records, *key):
    found = [r[len(key):] for r in records if tuple(r[:len(key)]) == key]
    need(len(found) == 1, f'row {key}')
    return found[0]


def claim(text, *statements):
    for phrase in statements:
        need(text.count(phrase) == 1, f'claim {phrase!r}')


def table(text, expected):
    actual = [tuple(c.strip() for c in line.strip('|').split('|'))
              for line in text.splitlines() if line.startswith('| ')]
    need(actual == expected, f'table starting with {expected[0][0]}')


def timing(abstract, interpretation, methods, results):
    grid = rows('penalties/grid.txt')
    need(one(grid, 'total') == '104976 bound_failures 0 integral_failures 0 control_failures 0'.split(),
         'finite grid checks')
    zero, _, changed = one(grid, 'state_zero')
    created, _, erased = one(grid, 'created')
    need(erased == '0', 'finite grid erasures')
    claim(methods, f'{int(zero):,} quadruples had exactly zero drift',
          f'{int(changed):,} had nonzero drift in continuous frost',
          f'Rounding created {created} additional cases and erased none',
          'rime on a fully melted surface')
    report = rows('penalties/weather.txt')
    info = one(report, 'pairs')
    n = sum(map(int, info[2:6]))
    need(n == int(info[0]) and info[1] == 'folds', 'fold sizes')
    pool = int(one(rows('transition/results.txt'), 'Training')[0])
    claim(abstract, f'On {n} previously inspected synthetic storm pairs')
    objectives = rows('penalties/results.txt')
    weights = [tuple(map(D, one(objectives, name)[:4])) for name in ('main', 'both')]
    need(weights == [(1, 5, 5, 1), (1, 5, 5, 9)], 'loss projections')
    trace = rows('penalties/trace.txt')
    branches = int(one(trace, 'pairs', str(n), 'branches')[0])
    samples = one(trace, 'method', 'cells')
    durations = one(rows('observations/results.txt'), 'By', 'common', 'minutes')
    by_minutes = dict(tuple(map(int, row.split('='))) for row in durations)
    need(sum(by_minutes.values()) == n and sorted(by_minutes) == [24, 32, 40, 48, 56],
         'common block durations')
    cells = int(one(trace, 'pairs', str(n), 'branches')[-1])
    need(cells == 4*n, 'schedule cells')
    claim(methods, f'Take the {by_minutes[40]} pairs with a 40-minute common block.',
          'advances 8 minutes, saves its state and advances another 32 minutes',
          'advances 32 minutes and then 8 minutes',
          f'{n} pairs gave {cells} combinations of order and schedule',
          'two state values after the first step, eleven fields describing the remaining block',
          f'folds contained {info[2]}, {info[3]}, {info[4]} and {info[5]} pairs')
    sites, remainder = divmod(int(samples[-1]), int(samples[0])+branches)
    need(branches == n*2 and remainder == 0 and sites == 16, 'registered sites')
    claim(methods, f'used {n} eligible pairs from {pool} previously examined synthetic pond pairs',
          f'checked {info[-1]} physical endpoints', f'{sites} fixed coordinates per branch',
          'weights (1, 5, 5, 1) with (1, 5, 5, 9)',
          'response(s) = y(wet first, s) − y(dry first, s)',
          'drift = response(late) − response(early)')
    arms = ('main', 'both', 'scaled', 'coarse')
    fits = arms[:3] + ('endpoint', 'history', 'schedule')
    errors = {m: list(map(D, one(report, 'errors', m, 'average'))) for m in (*fits, 'coarse')}
    drift = {(m, k): D(one(report, 'modes', m, k)[-1])
             for m, k in product(arms, ('ice', 'rough', 'normal'))}

    header = ('Measure', 'Lower weight', 'Higher weight', 'Scaled control', 'Uncorrected solver')
    expected = [header]
    for label, k in [('Thickness response drift (mm)', 'ice'),
                     ('Thickness response MAE (mm)', None),
                     ('Roughness response drift', 'rough'), ('Normal response drift', 'normal')]:
        values = [errors[m][3] if k is None else drift[m, k] for m in arms]
        expected.append((label, *(f'{v:.8f}' if v else '0' for v in values)))
    first, separator, _ = results.partition('**Which storms accounted')
    need(bool(separator), 'frost attribution heading')
    table(first, expected)
    need(all(errors['coarse'][3] < errors[m][3] for m in fits), 'six corrections')
    need(all(errors['main'][i] < errors['both'][i] < errors['scaled'][i] for i in (3, 8)),
         'both thickness references')
    for m in ('main', 'scaled'):
        need(drift['both', 'ice'] < drift[m, 'ice'], 'thickness drift')
        need(errors['both'][5] < errors[m][5] and
             all(errors['both'][j] > errors[m][j] for j in (4, 6, 7)), 'material errors')
    need(one(report, 'interaction', 'rule') == ['fail', 'coarse', 'rule', 'fail'], 'decision')
    claim(results, 'reduced thickness drift relative to both weighting controls',
          'rose slightly against the lower weight and fell slightly against the scaled control',
          'Roughness response error decreased, while normal response error and both material endpoint errors increased',
          'failed the [joint decision rule]', 'lower thickness response error than all six fits')

    packed = rows('penalties/packing.txt')
    gain = 100*(1-drift['both', 'ice']/drift['main', 'ice'])
    changes = []
    for k in ('rough', 'normal'):
        low, high = [list(map(D, one(packed, m, k)[:2])) for m in ('main', 'both')]
        for m, data in zip(('main', 'both'), (low, high)):
            need(abs(data[0]-drift[m, k]) <= D('1.01e-9'), 'original packed drift')
        need(all(b > a > 0 for a, b in zip(low, high)), 'drift increase')
        changes.append([100*(b/a-1) for a, b in zip(low, high)] +
                       [(high[0]-low[0])/(high[1]-low[1])])
    (r, u, a), (s, v, b) = changes
    claim(abstract, f'reduced drift in the predicted thickness contrast by {gain:.1f}%',
          'Its error against a common reference rose slightly.',
          f'rose by {r:.1f}% and {s:.1f}% with eight-bit frost and by {u:.1f}% and {v:.1f}% with continuous frost',
          'more accurately than all six learned corrections')
    claim(results, f'increased roughness drift by {r:.2f}% and normal drift by {s:.2f}%',
          f'increases persisted at {u:.2f}% and {v:.2f}%',
          f'absolute differences between weights were {a:.2f} and {b:.2f} times as large')


    pairs = rows('penalties/influence.txt')
    joint = {}
    for tag in ('byte', 'continuous'):
        cells = {key: int(one(pairs, 'joint', tag, *key)[0])
                 for key in product('LTH', repeat=3)}
        need(sum(cells.values()) == n and min(cells.values()) >= 0, 'joint coverage')
        joint[tag] = {k+l: cells['L', k, l] for k, l in product('LTH', repeat=2)}
    eligible = int(one(pairs, 'pairs', 'ice')[0])
    need(all(sum(d.values()) == eligible for d in joint.values()), 'paired denominator')
    for name in ('ice', 'byte_rough', 'byte_normal'):
        need(one(pairs, 'lost', name) == ['0', '0'], 'byte exclusion')
    audit = rows('penalties/exclusions.txt')
    unique = []
    for name in ('continuous_rough', 'continuous_normal'):
        need(one(pairs, 'lost', name)[0] == '1', 'continuous exclusion')
        need(one(pairs, 'omit_pair', name)[:3] == ['1', '0', str(n-1)], 'reversal')
        unique.append(one(audit, 'changed', 'direction', 'omitting', name, 'zero-based', 'pair'))
    need(unique[0] == unique[1] and 0 <= int(unique[0][0]) < n, 'same omitted pair')
    p, q = joint['byte'], joint['continuous']
    claim(abstract, f"Only {p['HH']} pairs showed all three changes together with eight-bit frost.",
          'Removing one pair from scoring reversed both continuous increases.')
    claim(results, f"in {p['HH']} of {n} pairs with eight-bit frost and {q['HH']} of {n} with continuous frost",
          'pooled directions survived every single-pair and whole-fold omission',
          'omitting the same single pair from scoring reversed both material increases',
          f"Of the {eligible} pairs with lower thickness drift, {p['TT']} tied on both material drifts",
          f"both material drifts fell in {q['LL']} pairs and rose in {q['HH']}")


    stages(interpretation, results, unique[0][0])
    contribution(results, n, unique[0][0])
    rounding(interpretation,results)


def rounding(interpretation,results):
    data = rows('offset-sweep/results.txt')
    binary = rows('offset-sweep/binary.txt')
    scale = int(one(data,'intervals')[2])
    need(scale==10**6,'offset scale')
    joint = {}
    for sample in ('all','omit30'):
        for channel in ('input','rough','normal','joint'):
            row = one(data,sample,channel)
            pos,mix,neg,limit = map(int,row[4:8])
            need(pos+mix+neg==scale and min(pos,mix,neg)>=0,'offset partition')
            independent = list(map(D,one(binary,sample,channel)))
            need(len(independent)==3 and abs(sum(independent)-1)<=D('2e-9'),'binary partition')
            need(limit==(656 if sample=='all' else 652),'offset grid bound')
            for x,y in zip((pos,mix,neg),independent,strict=True):
                need(abs(D(x)/scale-y)<=D(limit)/scale+D('5e-10'),'binary offset agreement')
            if channel=='joint':
                joint[sample] = tuple(f'{D(x)/10000:.2f}%' for x in (pos,neg))
            else:
                need(D(row[0])>D('1e-9'),'half-up directions')
    up,down = joint['all']
    p,q = joint['omit30']
    claim(interpretation, f'for frost, roughness and normals together over {down} of the offset range')
    claim(results, f'all three increased together over {up} of offsets and decreased together over {down}',
          f'Excluding pair 30 from scoring changes the shares to {p} and {q}.')
    energy = rows('drift-terms/results.txt')
    for method in ('segment','axes'):
        for gate in ('open','gated'):
            c,s,cross,total = [D(x)*10**9 for x in one(energy,gate,method,'all','difference')]
            need(c<0<total and cross>0 and abs(c+s+cross-total)<D('1e-5'),'drift components')
            need((c+s<0)==(gate=='open'),'squared terms')
            need(D(one(energy,gate,method,'omit30','difference')[-1])<0,'drift omission')
            if (gate,method)==('open','segment'):
                claim(results, f'two squared contributions together fell by {-(c+s):.2f} × 10⁻⁹',
                      f'cross term rose by {cross:.2f} × 10⁻⁹',
                      f'net increase of {total:.2f} × 10⁻⁹ in mean squared drift')

    bounds = rows('path-bounds/results.txt')
    def limits(gate, group, fit, term):
        lo, hi, _ = one(bounds, gate, group, fit, term)
        lower, upper = D(lo)*10**9, D(hi)*10**9
        need(lower <= upper, 'path interval')
        return lower, upper

    for gate in ('open', 'gated'):
        for group in ('all', 'omit30'):
            a, b = limits(gate, group, 'difference', 'D2')
            need(a == b and (a > 0 if group == 'all' else a < 0), 'path omission')
        need(limits(gate, 'all', 'difference', 'C2')[1] < 0, 'path contrast')
    for fit in ('main', 'both'):
        need(limits('open', 'all', fit, 'cross')[1] < 0, 'path cancellation')
    need(limits('gated', 'all', 'difference', 'squares')[0] > 0, 'path coverage')
    reduced = -limits('open', 'all', 'difference', 'squares')[1]
    increased = limits('open', 'all', 'difference', 'cross')[0]
    need(increased > reduced > 0, 'path signs')
    claim(results, 'On these 164 pairs, however, the [bounds for every path](path-bounds/Results.md)',
          'neither thickness nor rime reverses direction',
          f'sum of squares fell by at least {int(reduced*100)/100:.2f} × 10⁻⁹',
          f'cross term rose by at least {int(increased*100)/100:.2f} × 10⁻⁹',
          'They leave the sensitivity to omitting one storm unchanged.')


def contribution(results, n, omitted):
    """Independently reconstruct the omitted energy before coverage."""
    stage = rows('penalties/stages.txt')
    report = rows('penalties/counts.txt')
    full, removed = {}, {}

    def contains(token, value):
        lower, upper = map(D, token[1:-1].split(','))
        need(token[0] == '[' and token[-1] == ']' and lower <= value <= upper
             and upper-lower < D('1e-6'), 'contribution bounds')

    for kind in ('continuous', 'byte'):
        for j, arm in enumerate(('main', 'both')):
            values = []
            for key, size in [('all', n), ('omit'+omitted, n-1)]:
                rms = D(one(stage, 'rms', key, kind+'_input')[j])
                energy = D(size)*(255*rms)**2
                if kind == 'byte':
                    need(abs(energy-round(energy)) < D('1e-7'), 'integer energy')
                    energy = D(round(energy))
                values.append(energy)
            total, rest = values
            need(total >= rest, 'nonnegative pair energy')
            item = one(report, kind, arm)
            need(item[::2] == ['full', 'without', 'abs'+omitted], 'pair identity')
            for token, value in zip(item[1::2], (total, rest, (total-rest).sqrt())):
                contains(token, value)
            full[kind, arm], removed[kind, arm] = total, total-rest
    a, b = [removed['continuous', arm] for arm in ('main', 'both')]
    net = full['continuous', 'both']-full['continuous', 'main']
    need(b-a > net > 0 and removed['byte', 'both'] == removed['byte', 'main'] == 1,
         'omitted contribution')
    # Compute signed differences from the saved RMS records before rounding.
    expected = [('Storm pairs', 'Continuous frost', 'Eight-bit frost')]
    change = {}
    for key in ('continuous', 'byte'):
        total = full[key, 'both']-full[key, 'main']
        pair = removed[key, 'both']-removed[key, 'main']
        change[key] = (pair, total-pair, total)
    labels = [f'Pair {omitted}', f'Remaining {n-1}', f'All {n}']
    for name, x, y in zip(labels, change['continuous'], change['byte'], strict=True):
        expected.append((name, f'{x:+.6f}'.replace('-', '−'), f'{y:+.0f}' if y else '0'))
    table(results.split('**Which storms accounted')[1], expected)
    claim(results, 'Before applying the coverage mask, we [reconstructed its contribution]',
          f'magnitude of pair {omitted}’s drift rose from {a.sqrt():.3f} to {b.sqrt():.3f} codes',
          'one pair contributed more than the net increase',
          'With eight-bit frost, that pair contributed nothing to the increase.',
          'After rounding, its magnitude was one code at both weights.',
          f"The entire rise from {full['byte', 'main']} to {full['byte', 'both']} squared codes "
          f'came from the other {n-1} pairs collectively.')


def stages(interpretation, results, omitted):
    data = rows('penalties/stages.txt')
    supplement = (ROOT/'SUPPLEMENT.md').read_text(encoding='utf8')
    document = (ROOT/'penalties/Path.md').read_text(encoding='utf8')
    expected = [('Pairs', 'Frost', 'Base', 'Learned', 'Twice the product', 'Total')]
    shares = []

    def change(subset, field):
        low, high, delta, sign = one(data, 'rms', subset, field)
        d = D(high)-D(low)
        need(abs(D(delta)-d) <= D('2e-14') and D(low) > 0, 'stage arithmetic')
        need(abs(d) > D('1e-9') and sign == ('H' if d > 0 else 'L'), 'stage direction')
        return 100*d/D(low)

    for subset in ('all', 'omit'+omitted):
        need(change(subset, 'ice') < 0 < change(subset, 'rime'), 'input directions')
        for tag, label in [('continuous', 'Continuous'), ('byte', 'Eight bits')]:
            upward = subset == 'all' or tag == 'byte'
            for field in ('input', 'gated', 'base', 'rough', 'pre', 'normal'):
                need((change(subset, tag+'_'+field) > 0) == upward, 'material direction')
            terms = list(map(D, one(data, 'ms', subset, tag, 'difference')))
            need(len(terms) == 4 and abs(sum(terms[:3])-terms[3]) < D('1e-14'), 'signed terms')
            if subset == 'all':
                shares.append(100*terms[0]/terms[3])
            numbers = [f'{v*D("1e9"):+.3f}'.replace('-', '−') for v in terms]
            expected.append(('All 164' if subset == 'all' else 'Excluding '+omitted, label, *numbers))
    table(document, expected)
    claim(supplement, f'{shares[0]:.2f}% of the rise in mean squared roughness drift with continuous frost '
          f'and {shares[1]:.2f}% with eight-bit frost')
    claim(interpretation, 'drift had already increased in the frost input to the shader on the full set.')
    claim(results, f"rime drift rose by {change('all', 'rime'):.2f}%",
          f"rose by {change('all', 'continuous_input'):.2f}% before rounding and "
          f"{change('all', 'byte_input'):.2f}% after rounding",
          f'Omitting pair {omitted} reversed the continuous change at the input to the network',
          'Both shading measures followed the direction of the frost input in all four comparisons')


def history(results):
    report = rows('development/results.txt')
    sample = one(report, '96', 'storm', 'clusters,')
    need(sample[:2] == ['16', 'sites,'], 'development sites')
    claim(results, '96 new synthetic storms at 16 new sites', 'bank of 4,096 candidates',
          'Both advantages persisted under a two-second reference',
          'Both disappeared when the observation period had no wind')
    expected = [('Windy case, continuous reference', 'Last reading', 'Three readings', 'Reduction')]
    for wind, ref in product(('Wind', 'Calm'), (['Continuous'], ['Two', 'seconds'])):
        block = report[report.index([wind])+1:]
        start = block.index(ref) + 2
        single, history_fit = [list(map(D, one(block[start:start+6], arm, '4096')[:2]))
                       for arm in ('last', 'history')]
        if wind == 'Calm':
            need(single == history_fit, 'calm ties')
            continue
        gains = [x-y for x, y in zip(single, history_fit)]
        need(min(gains) > 0, 'windy improvement')
        share = 100*(1-gains[1]/(2*gains[0]))
        claim(results, f'{share:.2f}% of the endpoint improvement was in the shared magnitude')
        if ref == ['Continuous']:
            labels = ('Endpoint thickness MAE (mm)', 'MAE of the signed order effect (mm)')
            for label, x, y in zip(labels, single, history_fit):
                expected.append((label, f'{x:.9f}', f'{y:.9f}', f'{100*(1-y/x):.2f}%'))
            lo, hi = map(D, one(report, 'History', 'minus', 'last', 'paired', '95%', 'interval'))
            claim(results, f'history-minus-last endpoint difference was −{gains[0]:.6f} mm',
                  f'95% paired percentile interval was −{-lo:.6f} to −{-hi:.6f} mm',
                  'This interval applies only to endpoint error.')
    table(results, expected)


def signs(results):
    report = rows('chronology/results.txt')
    for step in ('2', '10'):
        scores = []
        for arm in ('WeatherFlag', 'Combined'):
            groups = [list(map(int, one(report, 'class', step, arm, label)[:3]))
                      for label in ('positive', 'negative', 'unresolved')]
            p, n, u = map(sum, groups)
            need((p, n, u) == (486, 22, 4), 'fixed reference groups')
            values = list(map(D, one(report, 'overall', step, arm)))
            pos, neg = groups[0][0], groups[1][1]
            bal = (D(pos)/p + D(neg)/n)/2
            need(abs(values[-1]-bal) <= D('1e-10'), 'balanced accuracy')
            scores.append((pos+neg, 100*bal, values[2], neg, groups))
        (c0, b0, a0, _, old), (c1, b1, a1, hits, new) = scores
        need(c0-c1 == 7 and b0 < b1 and a0 > a1, 'sign trade-off')
        if step == '2':
            total = p+n+u
            need(sum(g[0] for g in old) == total and new[0][2] == 4, 'predicted signs')
            claim(results, 'seven fewer correct signs')
            claim(results, f'[{total} synthetic windshield nights]',
                  'subtracted frost after 180 seconds parked from frost after 180 seconds idling',
                  'subtracted the cold-first response from the rain-first response',
                  'a positive interaction on every night under two-second replay',
                  f'cut mean absolute interaction error from {a0:.4f} to {a1:.4f}',
                  f'recovered {hits} of {n} negative signs but lost {p-new[0][0]} of {p} positive signs',
                  'including four predictions of zero', f'On the {p+n} nights with a resolved sign',
                  f'fell from {c0}/{p+n} to {c1}/{p+n}',
                  f'raised balanced accuracy from {b0:.2f}% to {b1:.2f}%',
                  'ten-second comparison also lost seven correct signs overall',
                  f'All {total} nights contributed to the error estimates')


def lighting(results):
    data = rows('sensitivity/transfer.txt')
    omissions = rows('sensitivity/omit.txt')
    values, reductions, reversals = {}, [], []
    fits = ('WeatherFlag', 'Combined')
    materials = ('analytic', 'table', 'neural')
    need(sum(r[:1] == ['cell'] for r in data[1:]) == 36, '36 lighting rows')
    for step, group in product(('2', '10'), ('plane', 'outside')):
        for arm in ('Replay', *fits):
            key = step, group, arm
            for material in materials:
                row = one(data, 'cell', *key, material)
                values[arm, material] = tuple(map(D, row[:2]))
            endpoint, interaction = [net-tab for net, tab in zip(
                values[arm, 'neural'], values[arm, 'table'])]
            need(endpoint > 0, 'table endpoint advantage')
            cell = one(omissions, 'cell', *key)
            need(sum(map(int, cell[2:5])) == 512, 'lighting sample size')
            need(abs(interaction-D(cell[0])) <= D('1.01e-10'), 'omission baseline')
            if group == 'outside' and arm in fits:
                retained = list(map(D, one(omissions, 'retained', *key, 'light')))
                need(len(retained) == 4 and interaction < 0, 'off-plane ranking')
                reversals.append({i for i, x in enumerate(retained) if x > 0})
            else:
                need(interaction > 0, 'other rankings')
        for material in materials:
            a, b = (values[arm, material][1] for arm in fits)
            need(a > b > 0, 'shaded decrease')
            reductions.append(100*(1-b/a))
    need(len(reductions) == 12 and len(reversals) == 4 and len(set.intersection(*reversals)) == 1,
         'common omitted light')
    claim(results, f'reduced shaded interaction error by {min(reductions):.1f}–{max(reductions):.1f}%',
          'across three materials, two light groups and two replay steps',
          'beat the network on endpoint error throughout',
          'under four off-plane lights disappeared when one light was removed in a post hoc check')


def site_identity(action):
    shifts = rows('sensitivity/identity.txt')
    original = rows('sensitivity/transfer.txt')
    pairs = [int(one(shifts, 'phase', str(i))[0]) for i in range(4)]
    need(all(0 < n <= 32 for n in pairs) and sum(pairs) == 80, 'exchange geometry')
    need(sum(r[0] in ('2', '10') for r in shifts) == 24, 'exchange rows')
    eps = D('1e-10')
    gains = reversals = single = 0
    comparisons = [('material', arm, (arm, 'neural'), (arm, 'table'))
                   for arm in ('Replay', 'WeatherFlag', 'Combined')]
    comparisons += [('forecast', mode, ('Combined', mode), ('WeatherFlag', mode))
                    for mode in ('analytic', 'table', 'neural')]
    for step, light in product(('2', '10'), ('plane', 'outside')):
        for kind, name, a, b in comparisons:
            record = one(shifts, step, light, kind, name)
            need(len(record) == 7, 'exchange columns')
            base, lo, hi, nightly_lo, nightly_hi = map(D, record[:5])
            first, second = [D(one(original, 'cell', step, light, *key)[1]) for key in (a, b)]
            need(abs(first-second-base) <= D('1.01e-10') and abs(base) > eps,
                 'exchange baseline')
            need(nightly_lo <= lo <= base <= hi <= nightly_hi, 'exchange containment')
            stable = lo > eps or hi < -eps
            flag, count = record[5:]
            need(flag == str(stable), 'exchange stability')
            need(count == '-' if stable else count.isdecimal() and 1 <= int(count) <= sum(pairs),
                 'exchange count')
            if kind == 'forecast':
                need(hi < -eps, 'exchange forecast')
                gains += 1
            elif name != 'Replay':
                need(lo < -eps and hi > eps, 'exchange reversal')
                reversals += 1
                single += count == '1'
            else:
                need(stable == (light == 'outside'), 'exchange replay')
    claim(action, 'exchanged entire reference traces between mutually nearest probes',
          'both forecasts and all 128 nights using that surface pattern',
          f'Across all {gains} comparisons, the extra frost reading still lowered shaded interaction error',
          f'Each of the {reversals} material rankings with forecast states could reverse',
          f'In {single} of those comparisons, one pair exchange could erase a strict preference',
          'The original labels are known.')


def light_history(action):
    """Reclassify each comparison from its numerical intervals."""
    balanced = rows('display/balanced.txt')
    shared = rows('display/sharing.txt')
    local = rows('display/mixtures.txt')
    need(len(balanced) == len(shared) == len(local) == 25, 'lighting count')
    eps = D('1e-10')
    outcomes = []
    for step, group, kind in product(('2','10'), ('plane','outside'), ('forecast','material')):
        keys = ('analytic','table','neural') if kind == 'forecast' else ('Replay','WeatherFlag','Combined')
        for model in keys:
            key = step, group, kind, model
            base, sample_low, sample_high, lo, hi, verdict, *_ = one(balanced, *key)
            r, x, y, l, h = map(D, (base, sample_low, sample_high, lo, hi))
            raw, left, right, _, _, result = one(local, *key)
            need(base == raw and abs(r)>eps and l<=x<=r<=y<=h, 'lighting baseline')
            need(D(left)<=x and D(right)>=y and D(left)<-eps and D(right)>eps and
                 result=='reversed', 'local interval')

            def classify(lower, upper, witness):
                if (witness[0]<-eps if r>0 else witness[1]>eps):
                    return 'reversed'
                if (lower>eps if r>0 else upper<-eps):
                    return 'stable'
                return 'unresolved'

            state = classify(l,h,(x,y))
            need(verdict == ('robust' if state=='stable' else state), 'balanced verdict')
            other, *fields = one(shared, *key)
            need(other == base and len(fields)==15, 'lighting scopes')
            states, ranges = [], []
            for j in range(5):
                low,high,decision = fields[3*j:3*j+3]
                a,b = D(low), D(high)
                ranges.append((a,b))
                need(a<=r<=b and classify(a,b,ranges[j%3])==decision, 'scope verdict')
                states.append(decision)
            if kind == 'forecast':
                need(r<0 and state=='stable' and states[3]=='stable' and
                     states[1]=='reversed', 'forecast light history')
            elif model == 'Replay':
                need(r<0 and state=='stable', 'replay light history')
            else:
                need(states[0]=='reversed', 'material light history')
                outcomes.append(state)
    need(len(outcomes)==8 and outcomes.count('reversed')==6 and
         outcomes.count('unresolved')==2, 'material decisions')
    claim(action, 'all 12 comparisons across the full range of common two-frame blend weights',
          'the table retained its advantage over the neural material in all four comparisons',
          'could reverse six of eight material rankings',
          'Bounds were inconclusive for the other two.',
          'won all 12 comparisons under any single mixture shared across all nights and sites',
          "selected using that night's errors and applied to all 64 sites, could reverse all 12 rankings",
          'one fixed direction for the whole study could reverse the ranking in each of eight comparisons')


def random_lights(action):
    records = rows('sampling/results.txt')
    need(len(records)==79, 'sampling count')
    for family in ('forecast','material'):
        for n in (1,4,512):
            bound, p, test, below, count, fail, total = one(records,'family',family,str(n))
            need((bound,test,count)==('log10_upper','below_0.05','fail_total'), 'sampling labels')
            cells = [r for r in records if r[2:3]==[family] and r[4]==str(n)]
            need(len(cells)==12 and all(D(r[5])<0 for r in cells if family=='forecast'),
                 'sampling signs')
            if family=='forecast':
                need(D(p)<-99 and below=='1', 'forecast probability')
            else:
                need(D(p)==0 and below=='0', 'material probability')
            if n==512:
                need((fail,total)==('-','-'), 'unobserved tail')
                continue
            expected = 0 if family=='forecast' else {1:14,4:759852}[n]
            need(int(fail)==expected and int(total)==32**n, 'sampling union')
            need(all(r[9]==r[10] and r[11]=='0' for r in cells), 'sampling ties')
            if family=='material':
                pct = 100*D(fail)/D(total)
                design = 'global' if n==1 else 'fold'
                claim(action, f'{int(fail):,} of {int(total):,} {design} assignments ({pct:.2f}%)')
    claim(action, 'won all 12 comparisons under every global and four-fold assignment',
          'probability of losing any of these strict wins was bounded above by 10⁻⁹⁹',
          'At least one table versus network ranking reversed',
          'the probability of at least one strict material reversal under nightly draws',
          'Its exact value remains unknown.')
    moments = rows('moments/results.txt')
    need(len(moments)==79, 'moment records')
    nightly = one(moments,'family','material','512')
    need(nightly[:3]==['plane','outside','union'] and nightly[-2:]==['above_0.05','1'],
         'moment threshold')
    a,b,p = map(D,nightly[3:6])
    for group,lower in [('plane',a),('outside',b)]:
        bounds = []
        for step,arm in product(('2','10'),('Replay','WeatherFlag','Combined')):
            row = one(moments,step,group,'material',arm,'512')
            first,second,value = map(D,row[-3:])
            need(second>0 and abs(max(D(0),first)**2/second-value)<D('1e-10'),
                 'moment polynomial')
            bounds.append(value)
        need(max(bounds)==lower, 'group maximum')
    need(abs(p-(a+b-a*b))<D('1e-10') and p>D('.05'), 'moment union')
    claim(action, f'**{D(int(p*10000))/100:.2f}% or more**')


def assignment(action):
    data = rows('availability/assignment.txt')
    need(one(data, 'calibration', 'matching_rows') == ['24576', 'seeds', '16', 'overlap', '0'],
         'calibration overlap')
    for i in range(4):
        need(one(data, 'fold', str(i)) == ['excluded']+['32']*4+['training']+['96']*4,
             'night assignment')
        need(one(data, 'coordinates', str(i)) == ['nights']+
             [str(128*int(i == j)) for j in range(4)], 'grid assignment')
    for key in ('neural', 'reference', 'lookup', 'audit'):
        need(one(data, 'path', key) == ['branches', '2048', 'sites_per_branch', '64'],
             'branch assignment')
    claim(action, 'Each forecast fold excludes 128 whole nights, 32 for each of four surface phases',
          'Both material fits exclude all four phases during calibration',
          'Each phase also selects its own set of sampling locations')


def windshield(section):
    data = rows('lookup/results.txt')
    starts = [i for i, row in enumerate(data) if row and row[0] in ('test:', 'longer:')]
    need([data[i] for i in starts] == [['test:', '128', 'nights'], ['longer:', '128', 'nights']],
         'windshield groups')
    for begin, end in zip(starts, starts[1:]+[len(data)]):
        group = data[begin:end]
        scores = [r for r in group if len(r) == 6 and r[0] == 'finer']
        fitted = one(scores, 'finer', 'lookup')
        network = one(scores, 'finer', 'neural')
        need(all(0 <= D(t) < D(n) for t, n in zip(fitted, network)), 'reference comparisons')
    # The final group is the longer-night test. Columns 3 and 4 are
    # order and action response errors, after the two endpoint errors.
    i = group.index(['stream', 'neural', 'minus', 'lookup'])
    lo, hi = group[i+2:i+4]
    need(lo[0] == '2.5%' and hi[0] == '97.5%' and
         all(D(lo[k]) < 0 < D(hi[k]) for k in (3, 4)), 'streaming response intervals')
    claim(section, 'reference states in two groups of 128 nights each',
          'the table had smaller errors on all four measures',
          'the intervals for the two response differences included zero')
    claim(section, 'a fitted table better reproduced roughness changes and a network better reproduced normal vector changes')


def acquisition(section):
    codes = rows('penalties/codes.txt')
    n, _, adjacent = one(codes, 'all')
    need(int(n) == (2*218**3+218)//3 and int(adjacent) == 2*217**2, 'code count')
    values = []
    for channel in ('roughness', 'normal'):
        need(all(D(v) == 0 for v in one(codes, 'base', 'drift', channel)), 'base drift')
        base = D(one(codes, 'base', 'error', channel)[0])
        neural = D(one(codes, 'neural', 'error', channel)[0])
        need(base == D(one(codes, 'reference', 'drift', channel)[0]) and
             0 < neural < base and D(one(codes, 'neural', 'drift', channel)[0]) > 0,
             'conditional errors')
        values.append((base, neural))
    r, v = values
    claim(section, f'{int(n):,} ordered quadruples with unchanged input contrast',
          'the base produced zero drift', f'were {r[0]:.6f} and {v[0]:.6f}',
          f'smaller errors of {r[1]:.6f} and {v[1]:.6f}',
          'Here the target follows the supplied inputs')
    fitted = rows('penalties/table.txt')
    for channel, direction, best in (('roughness', 'smaller', 'lookup'),
                                     ('normal', 'larger', 'neural')):
        table_err = list(map(D, one(fitted, 'lookup', 'error', channel)))
        network = list(map(D, one(codes, 'neural', 'error', channel)))
        for i, shifts in ((0, 'all'), (2, 'one')):
            gap = table_err[i]**2 - network[i]**2
            need((gap < -D('1e-14') if best == 'lookup' else gap > D('1e-14'))
                 and one(fitted, channel, shifts, 'fidelity') == [best], 'lookup ranking')
        claim(section, f'{channel} drift error was {direction}',
              f'({table_err[0]:.6f} versus {network[0]:.6f} RMS)')
    claim(section, 'Both rankings held for shifts of one code')
    sweep = one(rows('contact/timing.txt'), 'single')
    need(sweep == ['rejected', '16', 'tilted', '8', 'flat', '0', 'exact', '0'],
         'single sweep')
    total = sum(map(int, sweep[1:6:2]))
    hit = one(rows('contact/missing.txt'), 'asynchronous', 'exact', 'predictions')
    need(hit == '4 of 4, correct common-time predictions 0 of 4'.split(), 'exclusion counts')
    claim(section, 'a flat surface brightened while four lights fired in sequence',
          f'In {sweep[3]} of {total} orders, a tilted surface with constant diffuse gain',
          f'reproduced {hit[0]} of {hit[2][:-1]} excluded readings exactly',
          f'got {hit[-3]} of {hit[-1]} simultaneous targets right')


def traffic(section):
    import csv
    from fractions import Fraction as F
    with (ROOT/'traffic'/'volumes.csv').open(encoding='utf8',newline='') as f:
        data = list(csv.reader(f))
    passes = list(map(int,data[0][1:]))
    lkt = {n:D(v)*1000 for n,v in zip(passes,one(data,'LKT'))}
    coarse = [lkt[n] for n in range(0,41,10)]
    need(coarse==sorted(coarse,reverse=True), 'traffic coarse direction')
    pairs = [(lkt[q]-lkt[p],p,q) for p in passes for q in passes if p<q]
    rise,a,b = max(pairs)
    need((rise,a,b)==(8,25,30), 'traffic contrast')
    records = rows('traffic/results.txt')
    need(len(records)==49,'traffic row count')
    need(one(records,'LKT','rounded','ten','monotone')==['5','0','-'],'traffic coarse')
    n,d,w = one(records,'LKT','rounded','all','monotone')
    units = [D(1).scaleb(lkt[i].as_tuple().exponent)*1000 for i in (a,b)]
    need(units==[1,1],'traffic resolution')
    delta = (rise-sum(units)/2)/2
    need(n=='10' and w==f'{a},{b}' and F(d)==F(delta),'traffic precision')
    claim(section, "LKT plot's measured surface volume never increased at ten-pass checkpoints",
          f'Between passes {a} and {b} it rose by {rise:.0f} L',
          f'at least {delta:.1f} L of extra tolerance per observation after allowing for printed precision',
          'It cannot identify a physical cause or test a solver.')
    report = (ROOT/'traffic'/'README.md').read_text(encoding='utf8')
    def cell(value):
        return format(D(value.numerator)/value.denominator,'.2f').rstrip('0').rstrip('.')
    expected = [('Plot','Rule','All reported','Every tenth','Odd','Extra tolerance hidden by thinning')]
    zero = []
    for plot,shape in product(('HSM','LKT','UAT'),('monotone','convex')):
        all_pts,ten,odd = [F(one(records,plot,'rounded',grid,shape)[1])
                           for grid in ('all','ten','odd')]
        missing = F(one(records,'hidden',plot,'rounded',shape)[0])
        need(all_pts-ten==missing>0,'traffic thinning')
        if ten==0:
            zero.append((plot,shape))
        name = 'Nonincreasing' if shape=='monotone' else 'Also convex'
        expected.append((plot,name,*map(cell,(all_pts,ten,odd,missing))))
    need(zero==[('LKT','monotone')],'traffic compatibility')
    table(report,expected)


def registration(results):
    """Check strict and reversible comparisons separately, including both radius bounds."""
    data = rows('shift/results.txt')
    need(len(data) == 91 and data[0][5] == 'strict_limit_over_1048576', 'shift scale')
    grid = 2**20
    spacing = D(10)
    def record(t, channel, a, b, pose):
        r = one(data, str(t), channel, a, b, pose)
        need(len(r) == 10, 'shift length')
        for i in (1, 4, 7):
            x, y = map(D, r[i:i+2])
            need(x <= y, 'shift endpoints')
            label = ('first' if y < 0 else 'second' if x > 0 else 'tie'
                     if x == y else 'both_signs' if x < 0 < y else 'touches_zero')
            need(r[i+2] == label, 'shift sign')
        return r

    plan = (ROOT/'shift'/'Plan.md').read_text(encoding='utf8')
    need('15 × 11 interior sites of the original 17 × 13 grid' in plan
         and 'One spacing is one centimetre.' in plan, 'contact protocol')
    sites = 15*11
    radii = {}
    for channel in ('rough', 'normal'):
        for a, b in (('neural','omitted'), ('table','omitted'), ('neural','table')):
            common = record(8, channel, a, b, 'common')
            separate = record(8, channel, a, b, 'separate')
            need(record(12, channel, a, b, 'common') == record(12, channel, a, b, 'separate'),
                 'constant unstamped field')
            for t, pose in product(('2','14','16'), ('common','separate','local')):
                null = record(t, channel, a, b, pose)
                need(null[0] == 'tie' and null[3::3] == ['tie']*3, 'contact null')
            if b == 'omitted':
                need(common[6] == 'first', 'contact versus omission')
                need(separate[6] == ('first' if channel == 'rough' else 'both_signs'),
                     'branch translation')
            else:
                need(common[3] == 'second' and common[6] == 'both_signs', 'material reversal')
                low, high = map(int, common[0].split(':'))
                need(0 <= low < high <= grid//4 and low+1 == high, 'contact bracket')
                endpoints = {f'{spacing*i/grid:.3f}' for i in (low, high)}
                need(len(endpoints) == 1, 'contact rounding')
                radii[channel] = endpoints.pop()

    claim(results, f'For each of {sites} interior sites', 'mean squared error in that signed change',
          f'bilinear interpolation on a {spacing} mm grid',
          f'both the network and the fitted table beat omission on both channels for every shared translation up to {spacing/4} mm per axis',
          'At exact registration the table won both comparisons.',
          f"A tie first became possible at about {radii['rough']} mm for roughness and {radii['normal']} mm for normals.",
          f'Allowing each branch its own translation up to {spacing/4} mm could even let omission win either normal comparison.',
          'The roughness comparisons with omission remained strict.',
          'separate translations and a shared translation gave identical bounds',
          'all three methods tied.', 'They do not measure camera accuracy or human perception.')


def assemble(main, appendix):
    """Check claims within their own sections even after splitting the paper."""
    titles = ('A. Mechanism', 'B. Sensitivity', 'C. Defrost',
              'D. Registration', 'E. Measurement')
    blocks = appendix.split('\n## ')[1:]
    need(len(blocks) == len(titles), 'appendix count')
    for title, block in zip(titles, blocks):
        heading, _, body = block.partition('\n')
        need(heading == title and body.strip(), 'appendix heading ' + title)
        link = '(Appendices.md#' + title.lower().replace('. ', '-') + ')'
        need(main.count(link) == 1, 'appendix link ' + title)
        main = main.replace(link, link + '\n\n' + body.strip() + '\n\n')
    return main


def read_article():
    return assemble((ROOT/'PAPER.md').read_text(encoding='utf8'),
                    (ROOT/'Appendices.md').read_text(encoding='utf8'))


def check(text):
    def section(start, end):
        need(text.count(start) == text.count(end) == 1, start)
        return text.split(start)[1].split(end)[0]
    abstract = section('## Abstract', '## 1. ')
    interpretation = section('## 4. Interpretation and limits', '## Reproducibility')
    timing(abstract, interpretation, section('## 2. ', '## 3. '), section('### 3.1 ', '### 3.2 '))
    history(section('### 3.2 ', '### 3.3 '))
    action = section('### 3.3 ', '### 3.4 ')
    registration(section('### 3.4 ', '## 4. '))
    signs(action)
    lighting(action)
    assignment(action)
    site_identity(action)
    light_history(action)
    random_lights(action)
    traffic(section('## 4. Interpretation and limits','## Reproducibility'))
    acquisition(section('## 4. Interpretation and limits', '## Reproducibility'))
    windshield(interpretation)


if __name__ == '__main__':
    check(read_article())
    print('PASS article tables, schedule effects, history, sign counts and lighting comparisons')
