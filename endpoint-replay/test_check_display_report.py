from check_display_report import check
from test_display_report import report,peaks,common

ref = {(label,t):('0.200000000000','0.300000000000')
       for label in ('Normal chord','Roughness') for t in ('-2','-3','-4','All')}
for design in [('capacity',45248),('collision',(12,11,20,21,(2,4))),('fits',(2,4,{2:3,3:4,4:5}))]:
    text = report(design,peaks,common)
    check(text,ref)
for x,y in [('245,776','245,777'),('4 at −3','722 at −3'),('40 | 15','40 | 16'),
            ('0.200000000000','0.210000000000'),('Below reachable bound','No strict gain shown'),
            ('All | 0.100000000000','All | 0.110000000000')]:
    assert x in text
    try:
        check(text.replace(x,y,1),ref)
    except AssertionError:
        continue
    raise AssertionError('Altered display report accepted')
print('PASS corrupted size, count, site, comparator, status and pooled radius rejected')
