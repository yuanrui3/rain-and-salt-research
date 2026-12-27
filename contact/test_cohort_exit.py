"""Recover excluded-site changes and mask sensitivity from printed tables only."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPS = Q(1,10**12)


def read(name,columns):
    result = {}
    for row in (HERE/name).read_text().splitlines():
        cells = [v.strip() for v in row.split('|')[1:-1]]
        if len(cells)!=columns or cells[0]=='Method' or cells[0].startswith('---'):
            continue
        key = tuple(cells[:2]) if columns==7 else cells[0].lower()
        assert key not in result
        result[key] = cells[-5:] if columns==7 else cells[1:]
    return result


def sign(v):
    return int(v>EPS)-int(v< -EPS)


def check():
    archive = read('CohortResults.md',7)
    note = read('CohortExit.md',5)
    assert len(archive)==10 and len(note)==5
    records = (HERE/'results.txt').read_text().splitlines()
    assert records[1].split()[4]=='shared'
    for t,n in ((8,119),(10,56)):
        line, = [r for r in records[2:11] if r.split()[0]==str(t)]
        assert int(line.split()[4])==n
    crossings = 0
    for (method,channel),values in archive.items():
        j = ('roughness','normal').index(channel)
        printed = note[method][j].replace('−','-')
        crossing = note[method][j+2]
        crossings += int(crossing!='None')
        t,b,first,a,last = map(Q,values)
        assert abs(t-b-first)<=2*EPS and abs(t-a-last)<=2*EPS
        # Recover the exit group's time difference by subtracting
        # the two differences in membership, in addition to direct counts.
        direct = (119*a-56*b)/63
        via_membership = b+119*(first-last)/63
        assert abs(via_membership-direct)<=8*EPS
        assert f'{float(via_membership*10**6):+.3f}'==printed
        for i,k,h in product((-EPS,EPS),repeat=3):
            total,fixed,remain = t+i,a+k,b+h
            exit_change = (119*fixed-56*remain)/63
            assert abs(exit_change*10**6-Q(printed))<Q('0.0005')
            assert sign(exit_change)==sign(Q(printed))
            if crossing=='None':
                assert sign(total)==sign(fixed)!=0
            else:
                assert sign(total)==1 and sign(fixed)==-1
                root = 56*total/(56*total-119*fixed)
                assert 0<root<1 and abs(root-Q(crossing))<Q('0.00005')
            z = Q('0.14')
            change = (56*(1-z)*total+119*z*fixed)/(56+63*z)
            # Offset all errors by the first full mean. At the second
            # visit the retained-group mean becomes total.
            exit_mean = (119*fixed-56*total)/63
            assert change==(56*total+63*z*exit_mean)/(56+63*z)
            if method=='neural':
                assert sign(change)==(-1,1)[j]
    assert crossings==7
    print('PASS two cohort identities, 10 exit changes, seven crossings and 80 rounding corners')


if __name__=='__main__':
    check()
