from cadence import schedules,counts,union_counts,summary

example = [{0,2},{4},{1,3},{2,3},set(),{1}]
assert schedules(4,2)==[{0,2,4},{0,1,3,4}]
assert counts(example,4,2)==[4,6]
assert counts(example,4,4)==[3,5,4,5]
assert summary([3,5,4,5],4)==(3,0,5,1,2)
for m in range(1,5):
    assert counts(example,4,m)==union_counts(example,4,m)
for m in (0,-1,5):
    try:
        schedules(4,m)
    except ValueError:
        continue
    raise AssertionError('Invalid stride accepted')
print('Mandatory endpoints, duplicate cuts, phase ties and stride checks passed')
