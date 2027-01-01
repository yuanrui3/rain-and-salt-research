"""Independent one-second schedule for a synthetic single-clearance comparison."""
from dataclasses import dataclass

SECOND = 10**9


@dataclass(frozen=True)
class Schedule:
    segment: str
    first_ns: int
    count: int
    excluded: frozenset = frozenset()  # zero-based slots, determined before prediction

    def keys(self):
        if (type(self.segment) is not str or not self.segment.strip()
                or type(self.first_ns) is not int or self.first_ns < 0
                or type(self.count) is not int or self.count <= 0
                or type(self.excluded) is not frozenset
                or any(type(i) is not int or not 0 <= i < self.count for i in self.excluded)):
            raise ValueError('invalid schedule')
        return tuple((self.segment, self.first_ns + i*SECOND) for i in range(self.count))
