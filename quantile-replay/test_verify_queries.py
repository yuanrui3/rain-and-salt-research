from fractions import Fraction as Q
from search_weights import recover
from verify_queries import check_trace,reference,Unresolved

for x in [Q(1,4),Q(3,8),Q(1,2)]:
    try:
        reference([(0,0),(1,1)],[(Q(1,4),Q(1,2))],x)
    except Unresolved:
        pass
    else:
        raise AssertionError('Enclosure boundary accepted')

def verify(b):
    cuts = [Q(i,47) for i in (1,9,13,14,17,29,35,46)]
    brackets = [(c-Q(1,10**8),c+Q(1,10**8)) for c in cuts]
    rows = [[(0,'first'),(i+1,'last')] for i in range(len(cuts))]+[[(0,'same')]]
    trace = []
    def observe(x,keys):
        all_values = ['first' if x<=c else 'last' for c in cuts]+['same']
        values = tuple(all_values[k] for k in keys) if keys is not None else tuple(all_values)
        trace.append((x,keys,values))
        return values
    expected = {i:int(c*(2**b-1)+Q(1,2)) for i,c in enumerate(cuts)}
    codes,loads = recover(Q(0),Q(1),b,observe)
    def check(log,response=codes,counts=loads,oracle=expected):
        check_trace(Q(0),Q(1),b,log,rows,brackets,response,counts,oracle)
    check(trace)
    x,keys,values = trace[2]
    for log in [trace[:-1],trace[:2]+[(x,keys[::-1],values)]+trace[3:],
                trace[:2]+[(x,keys,values[::-1])]+trace[3:],trace[1:]]:
        try:
            check(log)
        except AssertionError:
            continue
        raise AssertionError('Bad observation accepted')
    # Keep the heat count intact while changing the last observation.
    end,indices,actual = trace[-1]
    full = tuple('first' if end<c else 'last' for c in cuts)+('same',)
    changed = dict(codes)
    changed[0] ^= 1
    for log,response,counts,oracle in [
            (trace[:-1]+[(end,None,full)],codes,loads,expected),
            (trace[:-1]+[(end,indices,actual[:-1])],codes,loads,expected),
            (trace,changed,loads,expected),
            (trace[:2],{},{},{})]:
        try:
            check(log,response,counts,oracle)
        except (AssertionError,ValueError):
            continue
        raise AssertionError('Silent alteration accepted')

for b in (1,4,8):
    verify(b)
print('PASS all probe paths, three ambiguous heats and twenty-four trace and count corruptions')
