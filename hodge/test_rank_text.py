"""Check both tables and the identities of separate-fit reversals."""
from collections import Counter
from audit_rank import HERE, load_results


def verify(text, data):
    lines = []
    for t in (12,8):
        for d in ('out','in'):
            for a,b in (('Split','Direct'),('Split','Cosine'),('Cosine','Direct')):
                values,_ = data[t,'analytic',d,2,a,b]
                numbers = ' | '.join(f'{x*1e6:.4f}'.replace('-','−') for x in values)
                lines.append(f'| {t} | {d} | {a} − {b} | {numbers} |')
    for side in (1,2,4,8,17):
        rows = {k:v for k,(_,v) in data.items() if k[3]==side}
        c = Counter(v[1] for v in rows.values())
        rev = {k for k,(x,_,y) in rows.items() if {x,y}=={'lower','higher'}}
        if side==2:
            assert rev=={(t,m,d,2,'Cosine','Direct') for t,m,d in
                         [(12,'table','in'),(13,'table','in'),(12,'neural','out')]}
            assert all(rows[k]==['higher','either','lower'] for k in rev)
        counts = (side,c['lower']+c['higher'],c['tie'],c['either'],c['one_sided'],len(rev))
        lines.append('| '+' | '.join(map(str,counts))+' |')
    assert lines==[l for l in text.splitlines() if l.startswith('| ') and l[2].isdigit()]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE/'Rank.md').read_text(encoding='utf8')
    data = load_results((HERE/'rank.txt').read_text())
    verify(text,data)
    for tag in ('−0.3246','−7.4932','−1.3288','108 | 0 | 26'):
        try:
            verify(text.replace(tag,'?'),data)
        except AssertionError:
            continue
        raise AssertionError(tag)
    print('PASS twelve comparisons, five count rows, three reversals and four altered cells')
