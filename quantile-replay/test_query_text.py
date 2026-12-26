from check_query_text import verify,phrases
from query_cost import summarize
from query_report import report


def fixture(b):
    return [summarize(m,b,[(1,{j:1 for j in range(b)}),(0,{})]) for m in (-2,-3,-4)]


tried = 0
for mask in range(8):
    ok = {b:fixture(b) for j,b in enumerate((1,4,8)) if mask>>j&1}
    failed = {b:('unresolved',-3,1,2,'probe') if b<8 else ('failed',None,None,None,'stream')
              for b in (1,4,8) if b not in ok}
    text = report(ok,failed,{b:(3*b+7)//8 for b in ok})
    p,g = phrases(text,2)
    paper = '**Recovering weights by replay.** '+' '.join(p)
    guide = '**Can we omit the stored weights?** '+' '.join(g)
    assert ('12 endpoint evaluations' in paper)==bool(ok)
    assert ('12 interior heats compared with 45' in guide)==(4 in ok)
    assert ('24 interior heats and recovered 3 bytes' in paper)==(8 in ok)
    verify(text,paper,guide,2)
    for item in p+g:
        try:
            verify(text,paper.replace(item,''),guide.replace(item,''),2)
        except AssertionError:
            tried += 1
        else:
            raise AssertionError('Missing statement accepted')
print('PASS eight availability patterns and',tried,'deleted claim checks')
