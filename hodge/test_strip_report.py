"""Check displayed counts, format expansions and time-specific decisions."""
from pathlib import Path
from strip_table import read, summary, MODES


def main():
    here = Path(__file__).resolve().parent
    article = (here/'StripResults.md').read_text()
    paper = (here.parent/'PAPER.md' if (here.parent/'PAPER.md').is_file()
             else here.parent/'Manuscript.md').read_text()
    rows = read()
    for row in rows:
        if (row['family'], row['material'], row['time']) in (
                ('Direct', 'analytic', '8'), ('Direct', 'analytic', '12')):
            line = (f"| {row['time']} s {row['assignment']} | {row['K']} | {row['span']} | "
                    f"{float(row['permuted']):.2f} | {row['mask']} | {row['strip']} | "
                    f"{row['rank']} | {row['indexed']} |")
            assert article.count(line) == 1
        assert sum(int(row[m.lower()]) == int(row['bytes']) for m in MODES) == 1
        assert int(row['raw']) == 215
        if row['change'] == 'zero':
            assert row['bytes'] == '11' and row['mode'] == 'Rank'
            continue
        if row['family'] == 'Direct':
            assert int(row['span']) < float(row['permuted'])
            early = row['time'] in ('3', '7', '8')
            assert row['mode'] == ('Strip' if early else 'Rank')
            assert row['advantage'] == ('yes' if early else 'no')
        else:
            assert row['mode'] == 'Rank' and row['advantage'] == 'no'
            assert int(row['strip']) > 214
    for family, change, n, low, high, total, indexed, *counts in summary(rows):
        if change == 'zero':
            assert n == 18
            continue
        assert n == 36
        group = [r for r in rows if r['change'] == change and r['family'] == family]
        sizes = [int(r['indexed']) for r in group]
        line = (f'| {family} | {low}–{high} | {total} | {indexed} | '
                f'{sum(x < 214 for x in sizes)} | {sizes.count(214)} | '
                f'{sum(x > 214 for x in sizes)} |')
        assert article.count(line) == 1
        if family == 'Direct':
            assert counts == [0, 0, 18, 18, 18]
            assert sum(int(r['rank']) for r in group) == total+60 == 3482
            saving = f'{1-indexed/(214*n):.1%}'
            assert saving == '53.7%' and saving in article and saving in paper
        if family == 'Split':
            assert sum(int(r['mask']) > 214 for r in group) == 22
    assert '77 bytes' in paper and '81 with an offset' in paper
    assert 'primary test' in article and 'failed' in article
    print('PASS lossless tables, offsets, expansions and primary decision')


if __name__ == '__main__':
    main()
