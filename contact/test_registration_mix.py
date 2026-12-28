from registration_mix import HERE,PLAN,sha256,c,limited,mix,EPS
from test_registration_trace import audit,bins,costs,check

assert __debug__ and sha256((HERE/'RegistrationMixPlan.md').read_bytes()).hexdigest()==PLAN
lines=(HERE/'registration-mix.txt').read_text().splitlines()[1:]
assert len(lines)==2
for k,line in enumerate(lines,1):
    record=line.split()
    assert int(record[0])==k
    best,_=limited(bins,list(mix(costs,k)),1,check)
    assert best>EPS and record[1]==f'{float(best):.14e}'
    actual=audit(list(map(int,record[-1].split(','))),record[1:])
    c.close(float(best),(k*actual[3]+(100-k)*actual[7])/100)
    assert actual[7]==actual[8]
    assert (min(actual[t] for t in [3,7,8])>1e-12)==(k==2)
assert record[2:4]==['78','3']
doc=(HERE/'RegistrationMix.md').read_text()
assert '78 of 221' in doc
for t in [3,7]:
    assert f'{actual[t]*1e6:+.3f}' in doc
