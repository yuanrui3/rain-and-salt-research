"""Recount with an independent numeric representation and check altered records."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from report import read, summarize


def number(part):
    n,_,d = part.partition('/')
    return D(n) / D(d or '1')


def percent(field):
    a,b = map(number,field.split(':'))
    return 100*(a+b*D(3).sqrt())


def check(bounds, counts):
    rows = {}
    for line in bounds.splitlines()[1:]:
        s,w,v,status,*pairs = line.split()
        if status == 'ok':
            rows[s,w,v] = [percent(t) for t in pairs[::2]]
    summaries = counts.splitlines()
    assert len(summaries) == 66 and len(rows) == 30
    for line in summaries[1:17]:
        wave,who,num,missing,*freq = line.split()
        group = [values for (s,w,v),values in rows.items() if w==wave and who in (s,'all')]
        assert len(group) == int(num)
        assert int(missing) == (12 if who=='all' else 4) - len(group)
        columns = list(zip(*[a+[max(a)] for a in group]))
        assert list(map(int,freq)) == [sum(z>t for z in col) for col in columns for t in (1,2,5)]
    for line in summaries[18:]:
        s,w,v,*info = line.split()
        if (s,w,v) not in rows:
            assert info == ['missing_0']
            continue
        a = rows[s,w,v]
        assert info[0] == ','.join(str(i+1) for i,z in enumerate(a) if z==max(a))
        assert info[1] == f'{max(a):.6f}'
        assert info[2:] == [min([str(i+1) for i,z in enumerate(a) if z>t],default='-')
                            for t in (1,2,5)]
    groups = {w:[a for (s,n,v),a in rows.items() if n==w] for w in ('700','900','1300','1500')}
    for w,extreme in zip(groups,('0.972761','0.666190','0.588909','12.439887')):
        assert f'{max(map(max,groups[w])):.6f}' == extreme
    assert [sum(a[i]>5 for a in groups['1500']) for i in range(6)] == [1,5,6,2,0,0]
    assert all(max(a)<1 for w in ('700','900','1300') for a in groups[w])
    assert rows['S3','1500','60'][0] == 0
    assert f"{rows['S3','1500','60'][2]:.6f}" == '5.003865'
    assert f"{rows['S3','1500','60'][3]:.6f}" == '5.271830'


def corruptions(text):
    lines = text.splitlines()
    yield '\n'.join(lines[:-1])
    yield '\n'.join(lines + lines[-1:])
    for before,after in [('missing_0','ok'),('S1 700 45','S2 700 45'),('0:30 ','0:60 '),
                         ('0:0 -','1:0 -'),('0:0 -','0:0 0:30:60'),('0:0 -','-1:0 0:30:60'),
                         ('0:30:90:150','0:30:30:150'),('0:30:90:150','0:30:90:151')]:
        altered = text.replace(before,after,1)
        assert altered != text
        yield altered


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    folder = Path(__file__).resolve().parent
    text = (folder/'bounds.txt').read_text()
    counts = (folder/'counts.txt').read_text()
    assert summarize(text) == counts
    with localcontext() as ctx:
        ctx.prec = 84
        check(text, counts)
    for altered in corruptions(text):
        try:
            read(altered)
        except (AssertionError,ValueError):
            continue
        raise AssertionError('altered record accepted')
    print('PASS independent counts, maxima, first crossing orders and 10 altered tables')
