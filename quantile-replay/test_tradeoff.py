from check_tradeoff import verify,sentence,scalar_sentence
from query_cost import summarize
from query_report import report

def table(b):
    return [summarize(m,b,[(1,{i:1 for i in range(b)})]) for m in (-2,-3,-4)]

rows = {b:table(b) for b in (1,4,8)}
text = report(rows,{}, {1:1,4:2,8:3})
s = sentence(text,1)+scalar_sentence(text,1)
assert '73.3% at four bits and 96.9% at eight bits' in s
assert '73.3% and 96.9%' in s
verify(s,text,1)
for broken in (s+s,s.replace('73.3','26.7'),s.replace('96.9','96.8')):
    try:
        verify(broken,text,1)
    except AssertionError:
        continue
    raise AssertionError('Bad query reduction accepted')
print('PASS independent query reductions and three altered summaries')

from check_tradeoff import endpoint_sentence
assert endpoint_sentence(text,1)==('Including the 4,326 endpoint observations common to both methods, '
                                  'the total number of individual symbol evaluations fell by 0.8% '
                                  'at four bits and 14.6% at eight bits.')
