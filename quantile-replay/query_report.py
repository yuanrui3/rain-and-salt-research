"""Keep every width, including any failed or ambiguous search."""
from query_cost import pool
from query_records import WIDTHS


def report(results,failures,payloads):
    if set(results)&set(failures) or set(results)|set(failures)!=set(WIDTHS):
        raise ValueError('Expected one decision for every width')
    if set(results)!=set(payloads):
        raise ValueError('A saving requires verified stream agreement')
    lines = ['# Reconstructing the probability stream from replay','',
             'The [protocol](Plan.md) counts queries separately from shared bytes. Each successful width reproduces the original stream including its padding. Boundary storage remains 8,868 bytes and each saved liquid state still costs two bytes.','',
             '| Bits | Outcome | Weight bytes omitted |',
             '| --- | --- | --- |']
    for b in WIDTHS:
        if b in results:
            total = pool(results[b])
            assert payloads[b]==(total.changed*b+7)//8
            lines.append(f'| {b} | exact | {payloads[b]:,} |')
        else:
            status,m,i,j,reason = failures[b]
            assert status in ('failed','unresolved')
            assert reason in ('probe','accounting','stream','reference')
            if reason=='stream':
                assert (m,i,j)==(None,None,None) and status=='failed'
                lines.append(f'| {b} | failed joint stream | — |')
                continue
            point = f'record {i}' if j is None else f'record {i} query {j}'
            lines.append(f'| {b} | {status} at {m} °C {point} ({reason}) | — |')
    if results:
        lines += ['','| Bits | Air (°C) | Changes | Endpoint heats | Interior symbol queries | Shared interior heats | Full grid heats | Peak interior heats | First peak (°C, record) |',
                  '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
        for b in WIDTHS:
            if b in failures:
                continue
            for m,row in zip((-2,-3,-4,'All'),[*results[b],pool(results[b])],strict=True):
                c = row.charges(b)
                t,k = row.witness
                lines.append(f"| {b} | {m} | {row.changed:,} | {c['endpoints']:,} | {c['individual']:,} | {c['shared']:,} | {c['full']:,} | {row.maximum:,} | ({t}, {k}) |")
    lines += ['','Each width pays for two endpoints per record and forecast. Shared counts combine times at the same interior heat within a record and forecast. Full grid evaluates all interior positions for records with at least one change. The peak counts interior heats for one record in one forecast. Record and query indices start at zero. All sums the counts and takes the first largest peak.',
              '', 'The comparison measures neither speed nor working memory. It assumes the sampled observation grid and its one-change guarantee.']
    return '\n'.join(lines)
