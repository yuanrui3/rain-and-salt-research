from test_median_report import text,prior,blocked
from check_median_text import phrases,verify

n = 0
for report in (text,blocked):
    p,g = phrases(report,prior)
    if report==text:
        assert 'beat only the equal blend' in g[0] and 'no comparison' in g[1]
    else:
        assert 'unresolved midpoint' in p[0] and 'not be certified' in g[0]
    body = '**One heat on the same partition.** '+' '.join(p)
    guide = '**What changes if we restore one heat?** '+' '.join(g)
    verify(report,prior,body,guide)
    for item in p+g:
        for replacement in ('',item+item):
            try:
                verify(report,prior,body.replace(item,replacement),guide.replace(item,replacement))
            except AssertionError:
                n += 1
            else:
                raise AssertionError('Bad summary accepted')
print('PASS both article paths and',n,'omitted or duplicated findings')
