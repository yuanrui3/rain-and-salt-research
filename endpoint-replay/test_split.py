from itertools import combinations,combinations_with_replacement,product
from split import construct
from audit_split import audit


def oracle(steps,ranks,m):
    for count in range(m):
        for points in combinations(range(1,m),count):
            seen = [set() for _ in range(count+1)]
            for step,q in zip(steps,ranks,strict=True):
                index = sum(p<=q for p in points)
                if seen[index]&step:
                    break
                seen[index].update(step)
            else:
                return count
    return None


n = 0
for length in range(5):
    for steps in product(({0},{1},{0,1}),repeat=length):
        for m in range(1,6):
            for ranks in combinations_with_replacement(range(m),length):
                points,proof = construct(steps,ranks,m)
                audit(steps,ranks,m,points,proof)
                assert (None if points is None else len(points))==oracle(steps,ranks,m)
                n += 1
print(n,'invented split problems verified by exhaustive boundary sets')
