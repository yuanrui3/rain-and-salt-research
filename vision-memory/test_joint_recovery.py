"""Check shared observations against conditional convolution and original marginals."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dropout import schedule
from joint_recovery import result, compare, describe
from joint_recovery_oracle import joint


def main():
    expected = {'current':12, 'persistence':10, 'history':8, 'fallback':12}
    table = []
    for p in (F(1,4), F(0), F(1,8), F(1,2)):
        counts = dict.fromkeys(expected, 0)
        for gap in (None, *range(3,17)):
            old = schedule('event', p, gap)
            record = result(p, gap)
            laws = record['laws']
            if p == F(1,4) and gap in (None,9,10,11,13):
                if gap == 10:
                    assert laws['fallback'] == first_gap
                else:
                    if gap == 9:
                        first_gap = laws['fallback']
                    for m in (('current','persistence','history') if gap is None else ('fallback',)):
                        entry = laws[m]
                        table.append([256*x for x in (*entry['cells'],entry['mean'],entry['either'])])
            for name, law in laws.items():
                points = [old['points'][name][t] for t in (6,7)]
                reference = joint(name,p,gap)
                if None in points:
                    assert reference is None and law is None
                    continue
                counts[name] += int(gap is not None)
                x = law['cells']
                assert x == reference and sum(x)==1 and min(x)>=0
                a, b = [v[1] for v in points]
                assert (a,b) == law['marginals'] == (x[2]+x[3], x[1]+x[3])
                assert law['mean']*2 == a+b == law['either']+law['both']
                assert law['both'] == x[3] and law['either'] == sum(x[1:])
                assert law['conditional'] == (x[3]/a if a else None)
                ctrl = law['redraw']
                assert ctrl == ((1-a)*(1-b),(1-a)*b,a*(1-b),a*b)
                d = law['covariance']
                assert d >= 0 and tuple(t-r for t,r in zip(x,ctrl)) == (d,-d,-d,d)
                if name in ('current','persistence') or p == 0:
                    assert not d
                if p == F(1,2) and name in ('current','persistence'):
                    assert x == (0,0,0,1)
            if gap == 11:
                assert laws['current'] == laws['fallback']
            # Post-enumeration algebra check for a first-window-only deletion.
            if gap in (9,10) and p < F(1,2):
                assert laws['fallback']['marginals'] == (p,p)
                assert laws['fallback']['covariance'] == p**2*(1-p)**2
            if p == F(1,4) and gap is None:
                assert laws['history']['cells'] == tuple(F(n,256) for n in (93,19,99,45))
            if p == F(1,4) and gap == 13:
                assert laws['fallback']['cells'] == tuple(F(n,64) for n in (21,7,27,9))
            for key, summary in record['contrasts'].items():
                panel = old['panels']['fallback' if key.startswith('fallback') else 'common']
                prior = panel['differences'][key+'/recovery']
                assert (summary is None) == (prior is None)
                if prior is not None:
                    delta = summary['delta']
                    assert delta['mean'] == prior
                    assert delta['either'] + delta['both'] == 2*prior
                    assert not summary['reversed']
                    assert (summary['equal_marginals'] and not summary['equal_cells']) == (
                        key=='fallback-current' and gap in (9,10) and p in (F(1,4), F(1,8)))
        assert counts == expected
    lines = Path(__file__).with_name('JointRecovery.md').read_text().splitlines()
    printed = [[int(x) for x in row.split('|')[2:-1]] for row in lines
               if row.startswith('| ') and not row.startswith('| Rule ')]
    assert table == printed
    # Same marginals with different dependence must not be declared identical.
    z, h = F(0), F(1,2)
    control = (F(1,4),)*4
    tie = compare(describe((h,z,z,h),control), describe((z,h,h,z),control))
    assert tie['equal_marginals'] and not tie['equal_cells'] and tie['ties']==['mean']
    assert tie['delta']==dict(mean=0,both=h,either=-h)
    print('PASS 60 schedules, 240 rule checks, conditional oracle, redraw and prior marginals')


if __name__ == '__main__':
    assert __debug__
    main()
