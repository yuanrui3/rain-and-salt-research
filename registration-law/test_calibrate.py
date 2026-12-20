"""No contact data. Analytic scores check both dependence families."""
from fractions import Fraction as Q
from itertools import product

from calibrate import baseline, difference, summarize
from check_laws import check


def fail(function,*args):
    try:
        function(*args)
    except (ValueError,ArithmeticError):
        return
    raise AssertionError('corruption accepted')


def run():
    p = {(i,j):i*j for i,j in product((-1,0,1), repeat=2)}
    fields = [p]*4
    row = '12 both_times {} 33554432 33554432 67108864 0 0 present'
    mock = row.format('----')+'\n'+row.format('++++')
    ref = baseline(mock)
    def sweep(depth):
        return {k:(Q(1,2),)*2 for k in ('----','++++')}
    report,proof = summarize(fields,ref,sweep,(2,3))
    text = report+'\n'+proof
    check(text,fields,8)
    assert report.count('certified')==4 and report.count('excluded')==4
    for line in report.splitlines()[4:]:
        r = line.split()
        goal = ('0 0 1 1' if r[3]=='any' else '1/2 1/2 1/2 1/2')
        assert ' '.join(r[4:8])==goal
    original = proof.splitlines()[1]
    changed = original.rsplit(' ',1)[0]+' '+','.join(['0']*16)
    fail(check,text.replace(original,changed),fields,8)
    fail(check,text.replace(original,proof.splitlines()[2]),fields,8)
    fail(check,text.replace(original,original.replace('low 0 0','low 0 1')),fields,8)
    fail(baseline,mock.splitlines()[0])
    fail(baseline,mock+'\n'+mock)
    fail(baseline,mock.replace('67108864','1'))
    fail(summarize,fields,ref,lambda d:{'----':(0,0)},(1,2))
    iid = (Q(1,4),)*2
    assert difference(iid,((Q(3,20),)*2,iid))[-1]=='certified'
    assert difference(iid,(iid,(Q(3,10),Q(7,20))))[-1]=='unresolved'
    assert difference(iid,(iid,(Q(3,10),Q(34,100))))[-1]=='excluded'
    print('PASS analytic sign law, exact threshold, partial bounds and seven fault checks')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
