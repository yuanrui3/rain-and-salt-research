"""Integer checks of the translated determinant. No archive access."""
from itertools import product


def determinant(rows):
    # Fraction-free elimination with row swaps.
    a = [list(row) for row in rows]
    n = len(a)
    assert all(len(row)==n for row in rows)
    sign, previous = 1,1
    for j in range(n-1):
        i = next((i for i in range(j,n) if a[i][j]),None)
        if i is None:
            return 0
        if i != j:
            a[i],a[j] = a[j],a[i]
            sign *= -1
        pivot = a[j][j]
        for i in range(j+1,n):
            for k in range(j+1,n):
                value = a[i][k]*pivot-a[i][j]*a[j][k]
                a[i][k], rem = divmod(value,previous)
                assert rem == 0
        previous = pivot
    return sign*a[-1][-1]


def monomials(x,y,z):
    return (x*x,y*y,z*z,x*y,x*z,y*z)


def direct(lamps,s):
    return determinant([monomials(*(a-b for a,b in zip(p,s))) for p in lamps])


def augmented(lamps,s):
    top = [(*monomials(*p),*p,1) for p in lamps]
    x,y,z = s
    return determinant(top+[
        (2*x,0,0,y,z,0,1,0,0,0),
        (0,2*y,0,x,0,z,0,1,0,0),
        (0,0,2*z,0,x,y,0,0,1,0),
        (0,0,0,0,0,0,x,y,z,2)])


def check():
    cone = [(x,s*y,z) for x,y,z in [(-3,4,5),(-4,3,5),(-5,12,13)] for s in (-1,1)]
    extra = cone[:-1]+[(0,0,1)]
    flat = [(i,i*i,1) for i in range(6)]
    assert direct(cone,(0,0,0)) == direct(flat,(0,0,0)) == 0
    assert direct(extra,(0,0,0))
    for lamps in (cone,extra,flat):
        for site in product(range(-2,3),repeat=3):
            d = direct(lamps,site)
            assert augmented(lamps,site) == 2*d
            assert direct([lamps[1],lamps[0],*lamps[2:]],site) == -d
            scale = lambda p: tuple(3*x for x in p)
            assert direct(list(map(scale,lamps)),scale(site)) == 3**12*d
            turn = lambda p: (-p[2],p[0],p[1])
            assert direct(list(map(turn,lamps)),turn(site)) == d
    print('PASS translated identity, swaps, scaling and signed permutation at 375 invented sites')


if __name__ == '__main__':
    check()
