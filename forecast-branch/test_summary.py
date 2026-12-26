from summary import classify,first,report,LIMIT

assert LIMIT==45247
assert classify(LIMIT,LIMIT,LIMIT+1)=='feasible'
assert classify(LIMIT,LIMIT+1,LIMIT+2)=='unresolved'
assert classify(LIMIT+1,LIMIT+1,LIMIT+1)=='impossible'
assert first([4,3,2],1)=='none'
assert first([4,3,2],2)=='2'
assert first([4,3,2],3)=='1'
assert first([4,3,2],4)=='0'
for case in [(0,1,2),(3,2,4),(2,4,3)]:
    try:
        classify(*case)
    except ValueError:
        continue
    raise AssertionError('Accepted invalid ordering')
details = [(6,5,0,0,0)]*3
singles = [[(5,5),(2,2),(1,1)]]*3
sample = report(details,13,0,singles,[(13,13,13),(4,4,5),(2,2,3)])
assert '| 1 | 2 | 4 | 4 | 5 | feasible |' in sample
print('PASS budget edges, unresolved certificates and informed code reuse')
