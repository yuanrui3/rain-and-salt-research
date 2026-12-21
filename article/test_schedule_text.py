"""Check article claims against the exact schedule weights and reported means."""
from fractions import Fraction as F
from schedule import HERE, archive, margins, interval, RESP, other_checks, show


def check(text, article, output):
    e,d,n,get = archive()
    report = output.splitlines()
    groups = {m:margins(e,m) for m in ('main','scaled','coarse')}
    for m, lines in groups.items():
        expected = set()
        for t in ('early','late'):
            for name in ('rime','rough','normal'):
                expected.add(t+'_'+name)
        expected.update(('rough_drift','normal_drift'))
        if m == 'coarse':
            expected.add('ice_drift')
            expected.update(t+'_'+k for t in ('early','late') for k in ('heat','ice'))
        assert set(other_checks(m,e,d,n)) == expected
        assert n[m] == n['both'] == [0]*4
        for k in (*RESP,'joint'):
            values = list(lines.values()) if k == 'joint' else [lines[k]]
            cells = [show(interval(values,q)) for q in (0,1,-1)]
            assert any(r.startswith(m+' '+k+' ') and r.split()[4:] == cells for r in report)
    labels = ('Thickness, ten-second reference','Thickness, two-second reference',
              'Roughness','Normal vector','All four together')
    for name,k in zip(labels,(*RESP,'joint'),strict=True):
        row = f'| {name} |'
        for m, lines in groups.items():
            values = list(lines.values()) if k == 'joint' else [lines[k]]
            bounds = interval(values)
            if m == 'coarse':
                assert bounds is None
                v = 'Never'
            elif bounds[2]:
                assert bounds == (0,1,True,True)
                v = 'Always'
            else:
                assert bounds[1:] == (1,False,True)
                v = f'{float(100*bounds[0]):.4f}%'
            row += f' {v} |'
        assert text.count(row) == 1
    combined = list(groups['main'].values())+list(groups['scaled'].values())
    point = interval(combined)[0]
    assert point == interval([groups['main']['normal_order']])[0]
    assert str(point) in text and f'{float(100*point):.2f}%' in article
    for q in (-1,1):
        assert f'{float(100*interval(combined,q)[0]):.4f}%' in text
    assert groups['main']['normal_order'] == (-8886,108659)
    for diff in groups['main']['normal_order']:
        assert f'{abs(diff)/1e11:.11f}' in text
    assert sum(a+b >= -200 for a,b in groups['main'].values()) == 3
    assert all(93*a+7*b < -10000 for a,b in combined)
    assert all(min(a,b)>0 for a,b in groups['coarse'].values())
    for phrase in ('50% chance','lost three of four','At 93% it won all four',
                   'eight failures','coarse solver won every response comparison'):
        assert phrase in article


def assignment(text):
    e,_,_,_ = archive()
    probabilities = [F(1)]*82+[F(86,100)]*82
    assert sum(probabilities)/164 == F(93,100)
    records = []
    for adjustment in (0,20000,-20000):
        loss = {}
        for m in ('both','main'):
            base = e[m,'early','normal_order']
            early = [base]*164
            if m == 'both':
                early = [base+adjustment]*82+[base-adjustment]*82
            late = [e[m,'late','normal_order']]*164
            for t,arr in zip(('early','late'),(early,late),strict=True):
                assert min(arr) >= 0 and sum(arr) == 164*e[m,t,'normal_order']
            loss[m] = sum(p*a+(1-p)*b for p,a,b in zip(probabilities,early,late,strict=True))/164
        delta = (loss['both']-loss['main'])/100
        records.append(delta)
        label = f'{float(delta):+.4f}'.replace('-','−')
        assert f'| {label} |' in text
    assert records[0] < -1 and records[1] > 1 and records[2] < -1
    assert records[1]-records[0] == records[0]-records[2] == 14


def main():
    path = HERE.parent/'PAPER.md'
    doc = (path if path.exists() else HERE.parent/'Manuscript.md').read_text()
    paragraph, = [s for s in doc.splitlines() if 'article/Schedules.md' in s]
    note = (HERE/'Schedules.md').read_text()
    output = (HERE/'schedule.txt').read_text()
    check(note, paragraph, output)
    assignment(note)
    for fragment in ('57.0367%', '92.5254%', '61.6781%', '18.2132%', 'Never',
                     '108759/117545','92.5246%', '0.00000108659','At 93%',
                     'lost three of four','eight failures','92.53%'):
        try:
            check(*(s.replace(fragment,'?') for s in (note,paragraph,output)))
        except AssertionError:
            continue
        raise AssertionError(fragment)
    print('PASS schedule thresholds, fixed safeguards and twelve altered claims')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
