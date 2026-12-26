from fractions import Fraction as Q
from query_study import evaluate
from query_report import report
from check_query_report import check

edges = (Q(0),Q(1))
def sample(x,keys):
    return [x<=Q(2,7)]

callbacks = dict.fromkeys((-2,-3,-4),sample)
chains = dict.fromkeys(callbacks,([[(0,True),(1,False)]],[(Q(2,7),Q(2,7))]))
reference = {t:{b:{0:{0:v}} for b,v in [(1,0),(4,4),(8,73)]} for t in callbacks}
streams = {1:bytes([0]),4:bytes([68,4]),8:bytes([73]*3)}
def run(raw):
    result = evaluate(edges,callbacks,chains,reference,raw)
    text = report(*result)
    check(text,1)
    return result[1]
assert run(streams)=={}
assert run({**streams,4:bytes([68,20])})=={4:('failed',None,None,None,'stream')}
reference[-3][8] = {}
assert run(streams)=={8:('failed',-3,0,None,'accounting')}
print('PASS coupled manufactured replay, failed stream padding and isolated branch error')
