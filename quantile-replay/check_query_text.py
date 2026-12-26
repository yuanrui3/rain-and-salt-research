"""Check numerical claims against the per-width rows including negative decisions."""
from pathlib import Path
from check_query_report import check

ROOT = Path(__file__).resolve().parents[1]


def phrases(text,records=2218):
    check(text,records)
    rows = [[v.strip() for v in line[1:-1].split('|')]
            for line in text.splitlines() if line.startswith(('| 1 |','| 4 |','| 8 |'))]
    totals = {r[0]:r[2:] for r in rows[3:] if r[1]=='All'}
    paper,guide = [],[]
    for bits,outcome,omitted in rows[:3]:
        if outcome!='exact':
            paper.append(f'The {bits}-bit check was inconclusive.' if outcome.startswith('unresolved')
                         else f'The {bits}-bit check failed.')
            continue
        changed,ends,individual,shared,full,peak,witness = totals[bits]
        paper.append(f'The {bits}-bit search used {shared} interior heats and recovered {omitted} bytes.')
        if bits=='4':
            guide.append(f'For four bits, grouping times by heat required {shared} interior heats compared with {full} for a full grid.')
    if totals:
        paper.append(f'Each verified width also required {6*records:,} endpoint evaluations.')
    if not guide:
        guide.append('The four-bit reconstruction remains unverified.')
    return paper,guide


def verify(report,paper,guide,records=2218):
    p,g = phrases(report,records)
    for text,marker,expected in [(paper,'**Recovering weights by replay.**',p),
                                 (guide,'**Can we omit the stored weights?**',g)]:
        assert text.count(marker)==1
        paragraph = text.split(marker)[1].split('\n\n',1)[0]
        for sentence in expected:
            assert paragraph.count(sentence)==1


if __name__=='__main__':
    verify((ROOT/'quantile-replay/Results.md').read_text(),(ROOT/'PAPER.md').read_text(),
           (ROOT/'normal-geometry/RestartGuide.md').read_text())
    print('PASS per-width summaries, shared queries and endpoint accounting')
