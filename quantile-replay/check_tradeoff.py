"""Verify the extra query cost of omitting the finite weight stream."""
from decimal import Decimal as D
from pathlib import Path
from check_query_report import check

ROOT = Path(__file__).resolve().parents[1]


def comparisons(text,records=2218):
    check(text,records)
    rows = [[x.strip().replace(',','') for x in line[1:-1].split('|')]
            for line in text.splitlines() if ' | All | ' in line]
    out = {}
    for b,t,changed,ends,single,shared,full,peak,witness in rows:
        if int(full)==0:
            continue
        share = 100*(1-D(shared)/D(full))
        out[int(b)] = share
    return out


def sentence(text,records=2218):
    values = comparisons(text,records)
    if 4 in values and 8 in values:
        return (f'Compared with probing every interior position, binary search reduced the '
                f'interior count by {values[4]:.1f}% at four bits and {values[8]:.1f}% at eight bits.')
    return 'At least one width lacks a verified nonempty comparison.'


def scalar_sentence(text,records=2218):
    values = comparisons(text,records)
    if not all(b in values for b in (4,8)):
        return ''
    a,b = (100*(1-D(bits)/D(2**bits-1)) for bits in (4,8))
    return (f'Counting each changed time separately instead gives reductions of {a:.1f}% '
            f'and {b:.1f}%, since each time uses four of fifteen or eight of 255 probes.')


def endpoint_sentence(text,records=2218):
    check(text,records)
    rates = {}
    for line in text.splitlines():
        if ' | All | ' not in line:
            continue
        key,_,changed,ends,individual,*_ = [x.strip().replace(',','') for x in line[1:-1].split('|')]
        baseline = 721*int(ends)
        full = (2**int(key)-1)*int(changed)
        rates[int(key)] = 100*(1-D(baseline+int(individual))/D(baseline+full))
    if not all(b in rates for b in (4,8)):
        return ''
    return (f'Including the {6*records*721:,} endpoint observations common to both methods, '
            f'the total number of individual symbol evaluations fell by {rates[4]:.1f}% '
            f'at four bits and {rates[8]:.1f}% at eight bits.')


def verify(article,text,records=2218):
    assert article.count(sentence(text,records))==1
    extra = scalar_sentence(text,records)
    if extra:
        assert article.count(extra)==1


if __name__=='__main__':
    verify((ROOT/'PAPER.md').read_text(),(ROOT/'quantile-replay/Results.md').read_text())
    note = endpoint_sentence((ROOT/'quantile-replay/Results.md').read_text())
    if note:
        assert (ROOT/'normal-geometry/RestartGuide.md').read_text().count(note)==1
    print('PASS shared interior counts against full grids, excluding endpoints')
