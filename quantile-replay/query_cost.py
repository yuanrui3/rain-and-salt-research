"""Count interior heats separately from individual coordinate queries."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Counts:
    records: int
    active: int
    changed: int
    interior: int
    maximum: int
    witness: tuple

    def charges(self,bits):
        if bits not in (1,4,8):
            raise ValueError('Unexpected width')
        return dict(endpoints=2*self.records,individual=self.changed*bits,
                    shared=self.interior,full=self.active*(2**bits-1))


def summarize(forecast,bits,records):
    if bits not in (1,4,8) or forecast not in (-2,-3,-4):
        raise ValueError('Unexpected request')
    active = changed = interior = size = 0
    peak = -1
    witness = None
    for index,(coordinates,loads) in enumerate(records):
        if not 0<=coordinates<=721 or type(coordinates)!=int:
            raise ValueError('Invalid observation count')
        if any(type(v)!=int or not 0<v<=coordinates for v in loads.values()):
            raise ValueError('Invalid shared query')
        count = len(loads)
        bound = sum(min(coordinates,1<<depth) for depth in range(bits))
        if sum(loads.values())!=coordinates*bits or count>bound:
            raise ValueError('Impossible query accounting')
        if count>peak:
            peak = count
            witness = (forecast,index)
        size += 1
        active += int(coordinates>0)
        changed += coordinates
        interior += count
    if not size:
        raise ValueError('Empty forecast')
    return Counts(size,active,changed,interior,peak,witness)


def pool(rows):
    rows = tuple(rows)
    if tuple(r.witness[0] for r in rows)!=(-2,-3,-4) or len({r.records for r in rows})!=1:
        raise ValueError('Expected ordered forecasts on one partition')
    winner = max(rows,key=lambda row:row.maximum)
    return Counts(sum(r.records for r in rows),sum(r.active for r in rows),
                  sum(r.changed for r in rows),sum(r.interior for r in rows),
                  winner.maximum,winner.witness)
