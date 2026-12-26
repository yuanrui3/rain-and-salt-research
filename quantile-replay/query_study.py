"""Aggregate three replay branches, validating the joint stream once per width."""
from query_records import WIDTHS,run_branch
from stream_check import compare


def evaluate(edges,callbacks,chains,reference,raw):
    summaries = {b:[] for b in WIDTHS}
    recovered = {b:{} for b in WIDTHS}
    failures = {}
    for temp in (-2,-3,-4):
        rows,brackets = chains[temp]
        outcomes,issues = run_branch(temp,edges,callbacks[temp],rows,brackets,reference[temp])
        for b,(status,i,j,reason,detail) in issues.items():
            failures.setdefault(b,(status,temp,i,j,'probe' if j is not None else 'accounting'))
        for b,(counts,values) in outcomes.items():
            summaries[b].append(counts)
            recovered[b][temp] = values
    verified,payloads = {},{}
    for b in WIDTHS:
        if b in failures:
            continue
        n = sum(s.changed for s in summaries[b])
        try:
            payloads[b] = compare(recovered[b],b,raw[b],n)
        except ArithmeticError:
            # Stream mismatch after all records is a separate comparison.
            failures[b] = ('failed',None,None,None,'stream')
        else:
            verified[b] = summaries[b]
    return verified,failures,payloads
