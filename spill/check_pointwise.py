"""Post hoc check of the existing bank site's every-map decisions."""
from audit_gate import independent
from datum_reference import connected, GATE, WALL
from robust_site import bounds


def thresholds(mask,opened):
    wet = [connected(z,opened,mask) for z in range(5)]
    assert wet[0]==0 and wet[-1]==65535
    assert all(a&b==a for a,b in zip(wet,wet[1:]))
    return tuple(next(z for z,bits in enumerate(wet) if bits&(1<<i)) for i in range(16))


def probe():
    gate = 1<<(16+WALL.index(GATE))
    rest = ((1<<23)-1)^gate
    fields = {}
    for g in (0,gate):
        for other in (0,rest):
            fields[g,other] = tuple(zip(thresholds(g|other,True),
                                        thresholds(g|other,False),strict=True))
    rows = list(independent().values())
    assert len(rows)==360
    for i in range(16):
        readings = tuple(tuple(fields[g,w][i] for w in (0,rest)) for g in (0,gate))
        yield sum(1<<j for j,(levels,_) in enumerate(rows) if bounds(readings,levels,3)[0]>0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    predicted = list(probe())
    # The full survey is used only to verify the resulting bit sets.
    from datum import summary
    expected = summary()[3]
    assert predicted==expected
    assert sum(value.bit_count() for value in predicted)==6
    print('All 5,760 site decisions matched including six guaranteed differences')
