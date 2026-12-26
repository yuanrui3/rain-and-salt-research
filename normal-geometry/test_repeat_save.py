from decimal import Decimal as D
from repeat_save import remaining,countdown

assert remaining([None,None,0,2],[D('.1'),D(1),None,None],1)==[D('.1'),1,D('1.1'),D('2.1')]
for edges in ([0],[1,0],[None,1],[-1]):
    try:
        remaining(edges,[0]*len(edges),1)
    except ValueError as error:
        assert 'Nondecreasing' in str(error)
    else:
        raise AssertionError('Invalid transition accepted')
for seconds in (1,3,5):
    for i in range(201):
        current,elapsed = 2*i+1,0
        while current>20*seconds:
            elapsed += seconds
            current -= 20*seconds
        assert countdown(i,seconds)==D(elapsed)+D(current)/20==D(2*i+1)/20
print('Invented terminal paths, stalls and countdown boundaries passed.')
