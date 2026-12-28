"""Validate the live shader separately from exact saved code transitions."""
from foot_boundary_snapshot import HERE,PLAN,D,live,integer,sha256
from foot_boundary_bits import code

DIGEST='b7327528ed13bfdf3ccdb81fce7d235ad7bb4b9b0c7f9f3bccd6277afc66f50a'

def decode(raw):
    assert __debug__ and sha256(raw).hexdigest()==DIGEST
    assert sha256((HERE/'BoundaryFixturePlan.md').read_bytes()).hexdigest()==PLAN
    rows=[]
    for seed,line in enumerate(raw.splitlines()):
        label,*nums=map(int,line.split())
        assert label==seed and len(nums)==130
        assert all(0<=x<=D and integer(x/D)==x for x in nums)
        rows.append(tuple(zip(nums[::2],nums[1::2],strict=True)))
    assert len(rows)==201
    return tuple(rows)

SAVED=decode((HERE/'foot-boundary-snapshot.txt').read_bytes())

def checked(seed,current):
    frozen=SAVED[seed]
    for row,stored in zip(current,frozen,strict=True):
        for value,num in zip(row,stored,strict=True):
            assert 0<=value<=1 and abs(value-num/D)<=1e-12
            for b in range(4,17):
                L=2**b-1
                assert code(value.as_integer_ratio(),L)==code((num,D),L)
    return [tuple(sorted(p)) for p in frozen]

def inputs(seed):
    return checked(seed,live(seed))
