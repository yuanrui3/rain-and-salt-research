"""Check the displayed table against aggregate values. No external data read."""
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {'L':'Loam','LS':'Loamy sand','SL':'Sandy loam'}


def audit(report, prose):
    lines = report.splitlines()
    assert lines[:2]==['selected_rows 1107540','cells_one_two_three 0 0 45']
    table = [row.strip('|').split('|') for row in prose.splitlines() if row.startswith('| ')][1:]
    assert len(table)==len(lines[3:])==9
    seen = set()
    values = []
    for record,row in zip(lines[3:],table,strict=True):
        t,p,*fields = record.split()
        label,h,a,first,second = map(str.strip,row)
        assert label==NAMES[t]+' '+p and label not in seen
        seen.add(label)
        def pair(s):
            return tuple(map(Q,s.strip('()').split(',')))
        u,v = pair(first),pair(second)
        assert [Q(h),Q(a),*u,*v]==list(map(Q,fields[:-1]))
        assert Q(h)<=u[0]<=v[0] and Q(a)<=v[1]<=u[1]
        assert fields[-1]==('yes' if u==v else 'no')
        values.append((Q(h),Q(a),u==v))
    heights,areas,common = zip(*values)
    assert (min(heights),max(heights))==(Q('0.095'),Q('1.045'))
    assert areas.count(0)==3 and sum(common)==6


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report = (HERE/'results.txt').read_text('ascii')
    prose = (HERE/'Results.md').read_text('utf8')
    audit(report,prose)
    for altered in (prose.replace('1.860','1.555'),prose.replace('Loamy sand R1','Loam R1')):
        try:
            audit(report,altered)
        except AssertionError:
            continue
        raise AssertionError('bad table accepted')
    print('PASS 54 published discrepancies, nine joint flags and two altered tables')
