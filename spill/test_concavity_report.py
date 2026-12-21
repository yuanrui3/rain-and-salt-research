"""Link the archive, the earlier single-bend scores, the report and the paper."""
from decimal import Decimal as D
from pathlib import Path

from concavity_table import read, table

HERE = Path(__file__).resolve().parent


def check(report,paper,archive,baseline):
    records = read(archive,baseline)
    assert table(records) in report
    assert report.count('| entries | positive |') == 4
    assert '164 previously inspected synthetic storm pairs' in report
    assert 'every increasing concave response with secant slopes between 0.18 and 0.66' in report
    assert '25 ordered entries for byte codes 0 through 4' in report
    assert 'post hoc check' in report and 'five invented pairs' in report
    assert 'No diagonal scaling was needed' in report
    assert 'This result covers eight-bit frost with reference coverage' in report
    assert 'a minimizer of the difference in mean squares' in report
    for rec in records:
        assert rec['method'] == 'entries' and rec['decision'] == 'positive'
        assert rec['L'] == rec['U']
        assert all(rec[x]=='0' for x in 'a b i j byte_a byte_b byte_i byte_j share_i'.split())
        key = {'164':'all','163':'omit30'}[rec['N']]
        old, = [s.split() for s in baseline.splitlines()
                if s.startswith(key+' byte decreasing_slope min ')]
        assert all(D(old[i]) == v for i,v in [(6,0),(7,D('.66')),(8,D('.18'))])
        assert abs(D(old[4])*D('.66')**2-D(rec['L'])) < D('1e-21')
        vals = [D(rec[x]) for x in ('main_rms','both_rms')]
        assert all(abs(v-D(w)) < D('1e-17') for v,w in zip(vals,old[9:11],strict=True))
        assert ' and '.join(format(v*10**6,'.2f') for v in vals)+' millionths' in report
    assert '164 synthetic pairs with eight-bit frost](spill/ConcavityResults.md)' in paper
    assert 'A constant slope of 0.18 attained the minimum difference in mean squared drift, ' + format(
        D(records[0]['L'])*10**8,'.5f')+' × 10⁻⁸' in paper
    assert 'ordering survived omission of pair 30' in paper
    assert 'With continuous frost a single decrease in slope could reverse the ordering.' in paper


if __name__ == '__main__':
    report = (HERE/'ConcavityResults.md').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    archive = (HERE/'concavity.txt').read_text()
    baseline = (HERE/'hinge.txt').read_text()
    check(report,paper,archive,baseline)
    for i,word in [(0,'260.42'),(0,'296.47'),(0,'25 ordered'),(0,'post hoc check'),
                   (0,'0.18 and 0.66'),(0,'| 164 | 0 | 124 |'),(1,'2.51938'),
                   (1,'omission of pair 30'),(2,'positive entries'),(3,'5.783689')]:
        args = [report,paper,archive,baseline]
        assert word in args[i]
        args[i] = args[i].replace(word,'0')
        try:
            check(*args)
        except (AssertionError,ValueError):
            continue
        raise AssertionError(word)
    print('PASS four scores, scaled single-bend comparison, manuscript and ten rejected edits')
