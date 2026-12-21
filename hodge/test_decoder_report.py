"""Recompute the printed summaries from the archived crossings."""
from collections import Counter
from decoder_cross import HERE, CONTRASTS, EPS, parse_cross, tag
from decoder_figure import draw


def check(rows, text):
    assert len(rows)==162
    assert all(None not in row.values() for row in rows)
    assert len({tuple(row[k] for k in ('time','material','spatial','grid')) for row in rows}) == 162
    cells = Counter()
    for r in rows:
        before = 'Agree' if r['input_gap'] <= EPS else 'Differ'
        after = 'Agree' if r['matched_gap'] <= EPS else 'Differ'
        stored = {'same':'Identical', 'scales':'Scales differ'}[r['bytes']]
        cells[before,stored,after] += 1
        if stored=='Identical' and after=='Differ':
            assert r['material']==('analytic' if before=='Agree' else 'table')
        assert tag(r,'AA','LL') == tag(r,'LA','LL') == tag(r,'AA','AL')
        assert r['max_angle'] < .104
        for letter in ('L','A'):
            assert r[letter+'_gap'] < EPS if after=='Agree' else r[letter+'_gap'] > EPS
            assert r[letter+'_area']==0 if after=='Agree' else r[letter+'_area']>.000045
    for (before,stored,after), n in cells.items():
        assert f'| {before} | {stored} | {after} | {n} |' in text
    shared = sum(v for (_,s,a),v in cells.items() if s=='Identical' and a=='Differ')
    assert f'In {shared} of {len(rows)} comparisons' in text
    titles = ['Both factors','Decoder on Linear bytes','Decoder on Arc bytes',
              'Bytes under Linear decoding','Bytes under Arc decoding']
    for title, (a,b) in zip(titles,CONTRASTS,strict=True):
        totals = Counter(tag(r,a,b) for r in rows)
        counts = [totals[k] for k in ('WW','WL','LW','LL','TT')]
        assert sum(counts)==len(rows)
        assert '| '+title+' | '+' | '.join(map(str,counts))+' |' in text
        if a[1]==b[1]:
            assert max(abs(r[a+s]-r[b+s]) for r in rows for s in ('_D','_E')) < 7.2e-9
    example = {r['time']:r for r in rows if (r['spatial'],r['material'],r['grid'])==
               ('Split','analytic','out')}
    assert example['8']['input_gap'] < 1e-17
    assert f"{example['8']['matched_gap']*1e6:.3f} × 10⁻⁶" in text
    assert example['12']['matched_gap'] < 1e-15
    assert f'All {4*len(rows)} reconstructions were valid' in text
    assert 'did not measure' in text or 'does not measure a visible difference' in text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = list(parse_cross((HERE/'decoder.txt').read_text().splitlines()))
    text = (HERE/'DecoderResults.md').read_text()
    check(rows,text)
    assert draw(rows)+'\n' == (HERE/'decoder.svg').read_text()
    for part in ['26 of 162','| 72 |','2.452','| 13 |','648 reconstructions','| 46 |']:
        try:
            check(rows,text.replace(part,'?'))
        except AssertionError:
            continue
        raise AssertionError(part)
    print('PASS crossing tables, plot and six rejected edits')
