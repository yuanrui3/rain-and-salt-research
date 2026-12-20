"""Choose a smallest set of extra zone readings for one fixed mask region."""
from shared_depth import rank, requirements


def choose(observations, zones, target, known_depth=False):
    if target not in ("roughness", "thickness"):
        raise ValueError("unknown target")
    depth, rough = requirements(zones)
    need = rough if target == "roughness" else depth
    basis = list(observations) + (depth if known_depth else [])
    n = len(zones)
    before = rank(basis, n)
    current = before
    picked = []
    for row in need:
        after = rank(basis+[row], n)
        if after > current:
            picked.append(row.index(1))
            basis.append(row)
            current = after
    assert len(picked) == rank(basis+need, n)-before
    return tuple(picked)
