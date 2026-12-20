"""Brute-force every sensor subset for invented three-zone systems."""
from itertools import combinations, product
from probe_count import choose


def test():
    zones = [(1, 0), (0, 1), (0, 0)]
    assert choose([(1, 1, 1)], zones, "roughness") == (0, 1)
    assert choose([(1, 1, 0)], zones, "roughness") == (0,)
    assert choose([(1, 1, 0)], zones, "roughness", True) == ()
    tested = 0
    for reading in product((0, 1), repeat=3):
        moves = [v for v in product((-1, 0, 1), repeat=3)
                 if sum(x*y for x, y in zip(v, reading, strict=True)) == 0]
        for masks in product(((0, 0), (1, 0), (0, 1)), repeat=3):
            active = [i for i, row in enumerate(masks) if any(row)]
            single = [i for i, row in enumerate(masks) if row[0]]
            for target, known in (("roughness", False), ("roughness", True),
                                  ("thickness", False)):
                need = active if target == "roughness" else single
                def sufficient(subset):
                    given = list(subset) + (single if known else [])
                    return all(not any(v[i] for i in need) for v in moves
                               if not any(v[i] for i in given))
                sizes = [n for n in range(len(active)+1)
                         for subset in combinations(active, n) if sufficient(subset)]
                picked = choose([reading], masks, target, known)
                assert sufficient(picked) and len(picked) == min(sizes)
                tested += 1
    assert tested == 648
    print("All 648 minimum sensor counts and constructed sets verified")


if __name__ == "__main__":
    test()
