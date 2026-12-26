"""One shared transfer versus independently selectable transfers."""
from itertools import product
from action_count import count
from recovery_window import Transfer


def maps(n):
    for low in range(n+1):
        yield Transfer(n,0,low,0)
        for k in range(1,n-low+1):
            for start in range(n-k+1):
                yield Transfer(n,start,low,k)


def responses(t,f,h):
    n = len(t)-1
    def after(i,d):
        return max(0,min(n,f(i)+d))
    return tuple(t[min(n,after(y,d)+a)]-t[after(x,d)]
                 for d in range(-h,h+1) for a in (0,1)
                 for x in range(n+1) for y in range(n+1))


cases = 0
for n in range(1,4):
    tables = list(product(range(2),repeat=n+1))
    for h in (0,1):
        answers = {t:[responses(t,f,h) for f in maps(n)] for t in tables}
        for left,right in product(tables,repeat=2):
            a,b = answers[left],answers[right]
            joint = len(set(zip(a,b)))
            projected = tuple(3*x+y for x,y in zip(left,right))
            assert joint==count(projected,h)
            separate = len(set(product(a,b)))
            assert separate==count(left,h)*count(right,h)
            assert max(count(left,h),count(right,h))<=joint<=min(len(a),separate)
            cases += 1
assert (3**3-1).bit_length()==5
print('Shared and independent counts verified on',cases,'invented pairs and horizons.')
