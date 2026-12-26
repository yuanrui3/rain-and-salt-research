from effective_trace import symbol,walk

assert symbol(255,0)==symbol(10,3)==(0,0)
assert symbol(240,1)==symbol(255,1)==(240,1)
assert symbol(11,1)==(11,1)
groups = [(i,i,row) for i,row in enumerate([
    [(0,0,240)],[(1,0,10),(1,1,1)],[(0,0,239)],[(0,1,0)],[(0,0,238)]])]
flags,reached,end = walk([(241,1),(11,2)],groups)
assert flags==[False,True,True,True,False]
assert end==[(238,0),(10,1)] and len(reached)==7
assert (10,2) not in reached and (11,1) not in reached
try:
    walk([(241,1),(11,2)],groups[1:])
except AssertionError:
    pass
else:
    raise AssertionError('Skipped raw transition undetected')
print('Both support plateaus, concurrent changes and omitted cuts passed')
