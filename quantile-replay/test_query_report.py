from query_report import report
from query_cost import summarize

def toy(b):
    return [summarize(m,b,[(1,{j:1 for j in range(b)}),(0,{})]) for m in (-2,-3,-4)]


results = {b:toy(b) for b in (1,4,8)}
payloads = {1:1,4:2,8:3}
text = report(results,{},payloads)
assert '| 8 | All | 3 | 12 | 24 | 24 | 765 | 8 | (-2, 0) |' in text
assert '| 1 | All | 3 | 12 | 3 | 3 | 3 | 1 | (-2, 0) |' in text
for mask in range(8):
    ok = {b:r for j,(b,r) in enumerate(results.items()) if mask>>j&1}
    failed = {b:('unresolved',-3,1,2,'probe') for b in results if b not in ok}
    text = report(ok,failed,{b:payloads[b] for b in ok})
    assert text.count('| exact |')==text.count(' | All | ')==len(ok)
    assert text.count('unresolved at -3 °C record 1 query 2')==len(failed)
print('PASS complete, partial and unresolved replay reports')

from check_query_report import check
text = report(results,{},payloads)
check(text,2)
for old,new in [('| 8 | exact | 3 |','| 8 | exact | 4 |'),
                ('| 765 |','| 764 |'),('| 24 |','| 25 |'),
                ('(-2, 0)','(-2, 2)'),('| 1 | All |','| 1 | -4 |')]:
    assert old in text
    try:
        check(text.replace(old,new,1),2)
    except AssertionError:
        continue
    raise AssertionError('Altered count accepted')
print('PASS five altered accounting claims rejected')
