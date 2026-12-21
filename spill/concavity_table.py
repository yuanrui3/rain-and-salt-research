"""Render the preregistered bounds and validate the printed precision."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ('N path knots L a b byte_a byte_b U i j byte_i byte_j share_i '
          'main_rms both_rms decision method iteration margin')
LABELS = {'entries':'positive', 'scaled':'positive', 'negative':'negative',
          'zero-witness':'zero-witness', 'unresolved':'unresolved'}


def read(text, baseline):
    lines = text.splitlines()
    assert lines[0] == HEADER and len(lines) == 5
    old = {}
    for row in baseline.splitlines():
        fields = row.split()
        if fields[1:3] == ['byte','decreasing_slope']:
            if fields[3] in ('min','max'):
                continue  # Witness rows follow the classification table.
            assert fields[5:] == ['positive']*3
            tag = {'all':164,'omit30':163}[fields[0]]
            assert tag not in old
            old[tag] = [int(x)+1 for x in fields[3:5]]
    assert set(old) == {163,164}
    data = []
    for index,line in enumerate(lines[1:]):
        fields = line.split()
        row = dict(zip(HEADER.split(),fields,strict=True))
        n,path,k = map(int,fields[:3])
        assert (n,path) == (164-index//2,index%2)
        assert k == old[n][path] and 2 <= k <= 256
        ids = {0:0,k-1:255}
        for lo,hi in ('ab','ij'):
            assert int(row[lo]) <= int(row[hi])
            for col in (lo,hi):
                pos, byte = int(row[col]), int(row['byte_'+col])
                assert 0 <= pos < k and 0 <= byte <= 255
                assert ids.setdefault(pos,byte) == byte
        pairs = sorted(ids.items())
        assert all(y-x >= j-i for (i,x),(j,y) in zip(pairs,pairs[1:]))
        share = F(row['share_i'])
        assert 0 <= share <= 1
        if row['i'] == row['j']:
            assert share == 0
        l,u,a,b = map(D,(row['L'],row['U'],row['main_rms'],row['both_rms']))
        assert all(v.is_finite() for v in (l,u,a,b))
        assert 0 <= min(a,b) and max(a,b) <= D('1.32') and l <= u
        # RMS values and U each have 17 significant digits. Bound the
        # discrepancy from rounding each separately, even near cancellation.
        with localcontext() as ctx:
            ctx.prec = 60
            da,db,du = [D(5).scaleb(x.adjusted()-17) if x else D(0) for x in (a,b,u)]
            assert abs((b*b-a*a)-u) <= du+da*(2*a+da)+db*(2*b+db)
        method = row['method']
        assert row['decision'] == LABELS[method]
        if path:
            assert row['decision'] == data[-1]['decision']
        if method == 'entries':
            assert l > 0
        elif method in ('negative','zero-witness'):
            assert (u < 0 if method == 'negative' else u == 0)
            assert int(row['j'])-int(row['i']) > 1 and 0 < share < 1
        else:
            assert l <= 0 < u
        if method == 'scaled':
            assert 0 <= int(row['iteration']) <= 32 and D(row['margin']) > 0
        else:
            assert row['iteration'] == row['margin'] == '-'
        data.append(row)
    return data


def table(data):
    lines = ['| Pairs | Path | Knots | Entry bound L | Edge minimum U | Test | Decision |',
             '|---:|---:|---:|---:|---:|---|---|']
    for row in data:
        values = [row[key] for key in ('N','path','knots')]
        values.extend(format(float(row[key]),'.6g') for key in ('L','U'))
        values.extend([row['method'],row['decision']])
        lines.append('| '+' | '.join(values)+' |')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(table(read((HERE/'concavity.txt').read_text(),(HERE/'hinge.txt').read_text())))
