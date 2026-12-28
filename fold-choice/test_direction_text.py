"""Verify paired frequency claims from the two-way tabulation."""
from pathlib import Path
here=Path(__file__).resolve().parent

def verify(doc,rows):
    assert len(rows)==18
    full={}
    for line,name in zip(rows[1:4],('Both rose','Both fell','Mixed'),strict=True):
        entries=list(map(int,line[1:]))
        assert entries[-1]==0
        full[line[0]]=entries[:3]
        expected=[name,*entries[:3],sum(entries)]
        assert '| '+' | '.join(map(str,expected))+' |' in doc
    totals=[sum(col) for col in zip(*full.values())]
    assert '| Total | '+' | '.join(map(str,[*totals,sum(totals)]))+' |' in doc
    summaries={tuple(r[:3]):list(map(int,r[3:])) for r in rows[6:]}
    for name,metric in (('rise','rose'),('fall','fell')):
        for kind,tail in (('byte','with eight-bit frost'),('continuous','with continuous frost'),('both','at both precisions')):
            count,stable=[summaries[name,kind,s][0] for s in ('full','stable')]
            title='Both shading drifts' if kind=='byte' else 'Both'
            assert f'| {title} {metric} {tail} | {count} | {stable} |' in doc
        final=summaries[name,'both','stable']
        assert final[0]==final[1] and final[-1]==summaries[name,'both','full'][-1]==0
    assert full['rise']==[10,18,4] and full['fall']==[5,20,3]
    assert [summaries[d,'both','stable'][0] for d in ('rise','fall')]==[4,11]
    assert [16-summaries[d,'both','stable'][-5] for d in ('rise','fall')]==[4,7]
    for phrase in ('**10 of 64 comparisons**','**Four** still did so','20 comparisons showed lower drift',
                   '11 retained that result','18 had **both fall**','In five other comparisons',
                   'four different draws','eleven persistent decreases came from seven draws',
                   'We did not test the error ranking after omissions.'):
        assert doc.count(phrase)==1,phrase

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    doc=(here/'PairedDirection.md').read_text()
    rows=[s.split() for s in (here/'paired-direction.txt').read_text().splitlines()]
    verify(doc,rows)
    for word in ('10 of 64','| 10 | 4 |','seven draws','| 28 | 20 |','| 5 | 20 | 3 |','after omissions.'):
        altered=doc.replace(word,'?')
        try:
            verify(altered,rows)
        except AssertionError:
            continue
        raise AssertionError('accepted altered claim '+word)
    print('PASS cross-table, stable counts, scope and six altered claims')
