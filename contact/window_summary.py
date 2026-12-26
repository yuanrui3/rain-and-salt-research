"""Merge dense, prevalidated single-stream contact flags on consecutive ticks."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Window:
    start: int
    stop: int
    first: int | None
    last: int | None
    loaded: int
    runs: int
    clear_from: int

    def append(self, right):
        if self.stop != right.start:
            raise ValueError('Need adjacent ordered windows')
        crosses = self.last == self.stop-1 and right.first == right.start
        return Window(self.start,right.stop,
                      right.first if self.first is None else self.first,
                      self.last if right.last is None else right.last,
                      self.loaded+right.loaded,self.runs+right.runs-int(crosses),
                      self.clear_from if right.clear_from == right.start else right.clear_from)

    def events(self, floor, minimum=1):
        if type(floor) is not int or type(minimum) is not int or minimum < 1:
            raise ValueError('Integer cutoff and positive minimum required')
        if self.first is None:
            return None,None,0,0,None
        tick = max(floor,self.clear_from)
        release = tick if self.stop-tick >= minimum else None
        return self.first,self.last,self.loaded,self.runs-1,release


def pack(start, flags):
    """L = loaded, C = clear, U = measured but neither. Missing is invalid."""
    if type(start) is not int or start < 0:
        raise ValueError('Invalid start')
    tick = start-1
    first = last = None
    runs = count = 0
    suffix = start
    for tick,c in enumerate(flags,start):
        if c not in ('L','C','U'):
            raise ValueError('Unknown flag')
        if c == 'L':
            if first is None:
                first = tick
            runs += last != tick-1
            last = tick
            count += 1
        if c != 'C':
            suffix = tick+1
    if tick < start:
        raise ValueError('Empty window')
    return Window(start,tick+1,first,last,count,runs,suffix)
