"""Reconcile displayed effects and article statements with all deletion cases."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def validate(doc, article, rows):
    assert len(rows) == 821
    names = {'ice':'Thickness', 'byte_rough':'Eight-bit roughness','byte_normal':'Eight-bit normal',
             'continuous_rough':'Continuous roughness','continuous_normal':'Continuous normal'}
    data = {(int(r[0]), r[2]):r for r in map(str.split, rows[1:])}
    assert len(data) == 820
    def switched(column, name):
        target = 'L' if name == 'ice' else 'H'
        entries = [data[j,name] for j in range(164)]
        assert all(r[column] in ('L','H') for r in entries)
        return {int(r[0]) for r in entries if r[column] != target}
    for column in (14,15):
        assert not switched(column,'ice')
        rough, normal = (switched(column, 'byte_'+k) for k in ('rough','normal'))
        c, d = (switched(column, 'continuous_'+k) for k in ('rough','normal'))
        assert c == d == ({30} if column == 14 else {30,106})
        assert (len(rough),len(normal),len(rough & normal),len(rough | normal)) == (
            (0,0,0,0) if column == 14 else (36,27,25,38))
    for phrase in ('| Eight-bit | 164 of 164 | 126 of 164 |',
                   '| Continuous | 163 of 164 | 162 of 164 |', 'in 36 comparisons',
                   'did so in 27', 'together in 25', '38 of 164 deletions'):
        assert phrase in doc
    for phrase in ('38 of 164 deletions', '126 of 164', '162 of 164', 'pairs 30 and 106'):
        assert phrase in article
    def fmt(x):
        return f'{D(x)*10**6:.3f}'.replace('-', '−')
    expected = []
    for j in (30,37,106):
        for name, label in names.items():
            if j != 30:
                if not name.startswith('byte_' if j == 37 else 'continuous_'):
                    continue
                assert j == min(range(164), key=lambda i:D(data[i,name][13]))
            cols = [str(j), label]+[fmt(data[j,name][i]) for i in (5,8,11)]
            expected.append('| '+' | '.join(cols)+' |')
    assert expected == [line for line in doc.splitlines() if line.startswith('| ') and line[2].isdigit()]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    validate((HERE/'Results.md').read_text(encoding='utf8'),
             (HERE.parent/'PAPER.md').read_text(encoding='utf8'),
             (HERE/'scores.txt').read_text(encoding='ascii').splitlines())
    print('PASS joint changes, article counts and nine displayed rows')
