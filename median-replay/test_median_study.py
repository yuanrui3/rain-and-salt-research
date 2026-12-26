"""No material simulation. Check every prior row and all forecast labels."""
from median_study import compare_prior,MODES,label

data = {m:{k:(.15+j/100,.0025) for j,k in enumerate(MODES)} for m in (2,3,4,'All')}
rows = [[str(-m) if m!='All' else 'All',label(k),f'{p:.12f}',f'{e**.5:.12f}']
        for m,branch in data.items() for k,(p,e) in branch.items()]
compare_prior(data,rows)
count = 0
for i in range(len(rows)):
    for j in range(4):
        bad = [r.copy() for r in rows]
        bad[i][j] = '0.000000000001'
        try:
            compare_prior(data,bad)
        except (ArithmeticError,ValueError):
            count += 1
        else:
            raise AssertionError('Altered control accepted')
print('PASS all 28 control rows and',count,'altered labels and measurements')
