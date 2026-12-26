from floor_report import render

a,b,c = (70,1),(20,1),(0,0)
def case(x,y,z):
    return ((x,1,3,a,b,c,3),(y,2,5,b,c,b,2),(z,19,6,12,c,b),
            'Agreement' if abs(y-z)<1e-12 else 'Unresolved')


example = {(2,0):case(.1,.2,.3),(3,0):case(.15,.3,.3),(4,0):case(.2,.25,.25),
           (2,1):case(.01,.02,.03),(3,1):case(.011,.015,.015),(4,1):case(.005,.01,.01)}
data = render(example)
assert '| Normal chord | -4 | -3 | -2 |' in data
assert '| Normal chord | All | 0.200000000000 | 0.300000000000 | 0.300000000000 | 0.000000000000 | Agreement |' in data
assert '| Roughness | All | 0.011000000000 | 0.020000000000 | 0.030000000000 | 0.010000000000 | Unresolved |' in data
assert '| Roughness | -3 | Reachable | 2 | 50 | (20,1) | (0,0) | (20,1) | 2 |' in data
assert '| Normal chord | -2 | 19 | 60 | 12 | (0,0) | (20,1) |' in data
print('PASS pooled extrema from different forecasts, unresolved gap and witness fields')
