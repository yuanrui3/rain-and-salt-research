"""Joint order of first presence and the two terminal runs on a sampled clock."""

PAIRS = frozenset(('00','01','10','11'))


def unpack(seen,order,terminal):
    if seen=='11':
        return order
    if terminal:
        return {'10':'A alone qualifies','01':'B alone qualifies','00':'neither qualifies'}[seen]
    return {'10':'A alone observed','01':'B alone observed','00':'neither observed'}[seen]


def possible(times,observations,span=2):
    """Each observation lists the feasible pairs of presence bits for one visit."""
    if (type(span) is not int or span<0 or not isinstance(times,(tuple,list))
            or not times or any(type(t) is not int for t in times) or times[0]!=0
            or any(a>=b for a,b in zip(times,times[1:]))):
        raise ValueError('invalid clock or minimum span')
    if not isinstance(observations,(tuple,list)) or len(observations)!=len(times):
        raise ValueError('one joint observation per planned visit required')
    # A qualifying terminal run must cover the last three visits and
    # reach at least span ticks back. The cutoff is common to both sites.
    latest = max((i for i,t in enumerate(times) if times[-1]-t>=span),default=-1)
    cutoff = min(len(times)-3,latest)
    # State holds appearance so far, first order, terminal eligibility
    # and which site's most recent absence is earlier.
    states = {('00','same','11' if cutoff>=0 else '00','same')}
    for i,allowed in enumerate(observations):
        if not isinstance(allowed,(set,frozenset)) or not allowed or not allowed<=PAIRS:
            raise ValueError('invalid joint observation')
        if i==0 and allowed!={'00'}:
            raise ValueError('baseline must establish absence at both sites')
        updated = set()
        for ever,first,alive,last in states:
            for bits in allowed:
                a,b = bits
                first_now = first
                if ever=='00' and a!=b:
                    first_now = 'A' if a=='1' else 'B'
                last_now = last if bits=='11' else {'00':'same','10':'A','01':'B'}[bits]
                seen = max(ever[0],a)+max(ever[1],b)
                eligible = alive if i<cutoff else min(alive[0],a)+min(alive[1],b)
                updated.add((seen,first_now,eligible,last_now))
        states = updated
    return frozenset((unpack(s,f,False),unpack(q,t,True)) for s,f,q,t in states)
