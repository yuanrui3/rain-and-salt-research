"""Compose endpoint storage, gross spill and unmet demand over ordered blocks."""
from typing import NamedTuple
from numbers import Rational


class Block(NamedTuple):
    """Use the same fixed capacity for each operation on a summary."""
    empty_end: Rational
    empty_spill: Rational
    full_spill: Rational
    empty_unmet: Rational
    full_unmet: Rational

    def read(self, capacity, x):
        if capacity <= 0 or not 0 <= x <= capacity:
            raise ValueError('invalid pond capacity or starting volume')
        a,s,t,d,e = self
        lo = d-e
        hi = capacity-t+s
        assert 0 <= lo <= hi <= capacity
        assert 0 <= a <= a+hi-lo <= capacity
        return a+min(max(0,x-lo),hi-lo), s+max(0,x-hi), e+max(0,lo-x)

    def then(self, capacity, second):
        def advance(x):
            y,spill,unmet = self.read(capacity,x)
            z,extra,shortfall = second.read(capacity,y)
            return z,spill+extra,unmet+shortfall
        end,s,d = advance(0)
        _,t,e = advance(capacity)
        return Block(end,s,t,d,e)


def step(capacity,q):
    if capacity <= 0:
        raise ValueError('capacity must be positive')
    return Block(min(max(0,q),capacity), max(0,q-capacity),
                 max(0,q), max(0,-q), max(0,-q-capacity))


def sequence(capacity,events):
    block = step(capacity,0)
    for q in events:
        block = block.then(capacity,step(capacity,q))
    return block


def transfer(up_cap,down_cap,up,down,events,actions):
    """Transfer by blocks. An action at j follows the first j inputs."""
    if any(not isinstance(j,int) or not 0 <= j <= len(events) for j in actions):
        raise ValueError('invalid action index')
    start = 0
    sent = unmet = lost = shortage = 0
    for stop in sorted(set(actions) | {len(events)}):
        up,s,u = sequence(up_cap,events[start:stop]).read(up_cap,up)
        down,w,d = sequence(down_cap,(s,actions.get(stop,0))).read(down_cap,down)
        sent += s
        unmet += u
        lost += w
        shortage += d
        start = stop
    return up,down,sent,unmet,lost,shortage
