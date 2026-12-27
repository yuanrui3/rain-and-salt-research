"""Render the checked material energies from saved rows, without re-evaluation."""
from pathlib import Path


def render(raw):
    rows = raw.splitlines()
    verdicts = {}
    titles = {'neural':'Network','lookup':'Table','difference':'Table minus network'}
    for row in rows:
        if row.startswith('decision '):
            _,group,field,verdict = row.split(maxsplit=3)
            verdicts[group,field] = verdict
    lead = {
        'table endpoints, network drift':'The table had smaller endpoint error. The network had smaller error in the change of contrasts.',
        'network endpoints, table drift':'The network had smaller endpoint error. The table had smaller error in the change of contrasts.',
        'network both':'The network had smaller error on both measures.',
        'table both':'The table had smaller error on both measures.',
        'tie':'At least one difference was within the fixed tolerance. The comparison did not establish a strict reversal.'
    }[verdicts['all','normal']]
    explanation = {
        'table endpoints, network drift':'The table wins on endpoints and the network wins on drift.',
        'network endpoints, table drift':'The network wins on endpoints and the table wins on drift.',
        'network both':'The network wins on both measures.',
        'table both':'The table wins on both measures.',
        'tie':'At least one measure ties within tolerance.'}
    lines = ['# Can endpoint accuracy miss an error in the change?',
             '', '**Normals on all quadruples.** '+lead,'',
             'The [design](Plan.md) holds the code tuples, site weights and squared Euclidean metric fixed. Only the response changes. We already knew the drift rankings. This is an accounting of errors on a finite synthetic grid.','',
             'The endpoint score averages the four squared errors. Contrast scores the signed difference between histories under each schedule. Drift scores the change of that difference across schedules. All three compare against the same analytic target. Each includes all 16 sites. Normal errors use the three vector components together.','',
             'The two case sets overlap. The one-code subset selects a schedule shift of exactly one code in either direction. All values use original squared units. Negative differences favor the table. A difference within 10⁻¹⁴ counts as a tie.','']
    for group,count,title in [('all',6906894,'All quadruples'),('one',94178,'One-code shifts')]:
        lines += [f'## {title} ({count:,})','']
        for channel in ('normal','roughness'):
            lines += [f'### {channel.capitalize()}','',
                      '| Method | Endpoint | Contrast | Drift |',
                      '|---|---:|---:|---:|']
            data = [r.split()[2:] for r in rows if r.startswith(group+' '+channel+' ')]
            def values(start,stop):
                for row in data:
                    text = ' | '.join(f'{float(x):.7e}' for x in row[start:stop])
                    yield f'| {titles[row[0]]} | {text} |'
            lines.extend(values(5,8))
            lines += ['', '| Method | Level | History | Schedule | Interaction |',
                      '|---|---:|---:|---:|---:|']
            lines.extend(values(1,5))
            lines += ['', explanation[verdicts[group,channel]],'']
    lines += ['## Reading the split','',
              'The four components sum to the endpoint score before rounding. Four times the sum of history and interaction gives the contrast score. Sixteen times interaction gives the drift score. In the full set, exchanging the history and schedule axes preserves the grid, so their energies agree. Restricting only the schedule shift can break that symmetry.','',
              'The [independent calculation](diagonal.py) groups ordered pairs by the sum of their codes. It enumerates both one-code directions directly and checks endpoint frequencies. The [saved rows](results.txt) retain the differences before display rounding.','',
              'Each method approximates a known target that can itself be evaluated. No result establishes performance on natural ice, a visible improvement or a frame-time saving.','']
    return '\n'.join(lines)


if __name__=='__main__':
    print(render(Path(__file__).with_name('results.txt').read_text()),end='')
