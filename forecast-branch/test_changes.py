from changes import at_zero,walk
roots = [[(1,1),(2,3)],[(1,1)]]
assert at_zero([0,1,3],roots)==[[0,0],[1,1],[2,1]]
try:
    at_zero([2],roots)
except ArithmeticError:
    pass
else:
    raise AssertionError('Ambiguous endpoint accepted')
initial = [[241,2],[11,2],[23,0],[241,4]]
steps = [(1,1,[(0,0,240),(2,0,22)]),
         (2,2,[(1,0,10),(1,1,1),(3,1,3)]),
         (3,3,[(1,1,0),(2,0,21),(0,0,239)]),
         (4,4,[(0,1,1),(0,0,238)])]
assert walk(initial,steps)==[(),(1,3),(0,),(0,)]
assert initial[0]==[241,2]
try:
    walk(initial,steps[2:])
except AssertionError:
    pass
else:
    raise AssertionError('Missing transition accepted')
print('PASS raw ties, grouped saturation, base states and simultaneous changes')
