from test_floor_report import data
from check_floor_report import check

check(data)
for a,b in [('-4 | -3 | -2','-2 | -3 | -2'),('0.010000000000 | Unresolved','0.020000000000 | Unresolved'),
            ('| 12 |','| 16 |'),('50 | (20,1)','51 | (20,1)'),('0.020000000000 | 0.030000000000 | 0.010000000000 | Unresolved','0.020000000000 | 0.030000000000 | 0.010000000000 | Agreement')]:
    assert a in data
    try:
        check(data.replace(a,b,1))
    except AssertionError:
        continue
    raise AssertionError('Altered report passed')
print('PASS altered source, gap, site, time and decision rejected')
