"""Execute one forecast through a replay-only interface before reading expected codes."""
from bisect import bisect_left
from search_weights import recover
from verify_queries import check_trace,Unresolved,reference as symbol_at
from query_cost import summarize

WIDTHS = (1,4,8)


def separate(heat,brackets):
    i = bisect_left(brackets,heat,key=lambda t:t[1])
    if i<len(brackets) and brackets[i][0]<=heat:
        raise Unresolved((heat,brackets[i]))


def record(left,right,observe):
    # Endpoints are the only cache shared by different widths.
    ends = {x:tuple(observe(x,None)) for x in (left,right)}
    for bits in WIDTHS:
        trace = []
        def ask(x,keys):
            values = ends[x] if keys is None else tuple(observe(x,keys))
            trace.append((x,keys,values))
            return values
        try:
            codes,loads = recover(left,right,bits,ask)
        except (ArithmeticError,ValueError,AssertionError) as error:
            yield bits,trace,None,None,error
        else:
            yield bits,trace,codes,loads,None


def run_branch(temp,edges,observe,rows,brackets,reference):
    failures = {}
    costs = {b:[] for b in WIDTHS}
    found = {b:{} for b in WIDTHS}
    for i,(l,r) in enumerate(zip(edges,edges[1:])):
        for bits,trace,codes,loads,error in record(l,r,observe):
            if bits in failures:
                continue
            j = -1
            try:
                for j,(x,keys,values) in enumerate(trace):
                    separate(x,brackets)
                    indices = range(len(rows)) if keys is None else keys
                    for k,v in zip(indices,values,strict=True):
                        if v!=symbol_at(rows[k],brackets,x):
                            raise ArithmeticError((x,k,v))
                if error is not None:
                    raise error
                # Remaining checks concern the record as a whole.
                j = None
                expected = reference[bits].get(i,{})
                check_trace(l,r,bits,trace,rows,brackets,codes,loads,expected)
            except (AssertionError,ArithmeticError,ValueError) as exc:
                status = 'unresolved' if isinstance(exc,Unresolved) else 'failed'
                failures[bits] = status,i,j,type(exc).__name__,str(exc)
                continue
            costs[bits].append((len(codes),loads))
            if codes:
                found[bits][i] = codes
    outcomes = {}
    for b in WIDTHS:
        if b not in failures:
            assert found[b]==reference[b]
            outcomes[b] = summarize(temp,b,costs[b]),found[b]
    return outcomes,failures
