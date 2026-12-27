"""Compare response windows to direct clipped pair transitions at every horizon."""
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_HALF_UP
from pathlib import Path
from interior import partitions,tables,first,summary,witness


def step(q,z):
    return tuple(min(255,max(0,v+z)) for v in q)


def graph():
    states={(128,127)}
    for _ in range(16):
        states={step(p,z) for p in states for z in (-1,0,1)}
    start=sorted(states)
    assert start==[(a+1,a) for a in range(111,144)]
    layers=[]
    for _ in range(16):
        adj={q:tuple(step(q,z) for z in (-1,0,1)) for q in states}
        layers.append(adj)
        states={u for successors in adj.values() for u in successors}
    return start,layers,states


def canonical(seq):
    names={}
    return tuple(names.setdefault(t,len(names)) for t in seq)


def score(values,graph_data):
    start,layers,states=graph_data
    labels={q:values[q[0]]-values[q[1]] for q in states}
    sizes=[]
    for h,pred in enumerate(partitions(values)):
        actual=canonical(labels[p] for p in start)
        assert canonical(pred)==actual
        sizes.append(len(set(actual)))
        if h<16:
            ids={}
            labels={q:ids.setdefault(tuple(labels[p] for p in nb),len(ids))
                    for q,nb in layers[-1-h].items()}
    assert sizes==sorted(sizes) and len(sizes)==17
    return sizes


def validate(root):
    g=graph()
    assert score(range(256),g)==[1]*17
    affine=[F(9,100)+F(42*i,25500) for i in range(256)]
    assert score(affine,g)==[1]*17
    firsts=[]
    summaries=[]
    for mode,bits,fields,rows in tables(root):
        with localcontext() as ctx:
            ctx.prec=100
            assert all(tuple(int((Decimal.from_float(float(v))*(2**bits-1)).to_integral_value(rounding=ROUND_HALF_UP))
                             for v in row)==q for row,q in zip(fields,rows))
        sizes=[score(row,g) for row in rows]
        earliest=[next((j for j,s in enumerate(col) if s==33),None) for col in sizes]
        assert earliest==[first(row) for row in rows]
        report=[]
        for h in (0,4,5,16):
            col=sorted(s[h] for s in sizes)
            report.append((h,col[0],(col[7]+col[8])/2,col[-1],sum(t==33 for t in col)))
        assert report==list(summary(rows))
        if mode=='neural' and bits==8:
            assert report[-1][-1]==5
            assert witness(rows[0])==(111,114,1,2,0,1)
            def difference(q):
                return rows[0][q[0]]-rows[0][q[1]]
            for z in (-1,0,1):
                assert difference(step((112,111),z))==difference(step((115,114),z))
            assert [difference(step(step(q,1),1)) for q in [(112,111),(115,114)]]==[0,1]
        if mode=='base':
            rational=tuple(int(v*(2**bits-1)+F(1,2)) for v in affine)
            assert all(row==rational for row in rows)
            if bits==12:
                assert (affine[1]-affine[0])*4095==F(5733,850)
                inc=[y-x for x,y in zip(rational,rational[1:])]
                assert all(inc[j]==inc[j+4] for j in range(106,145))
                assert sorted(inc[106:110])==[6,7,7,7]
                assert [k for k in range(95,156) if inc[k]!=inc[k+4]]==[101,102,148,149]
        header=f'| {mode} | {bits} | '
        summaries.append(header+' | '.join(f'{a}, {b:g}, {c} ({d})' for _,a,b,c,d in report)+' |')
        firsts.append(header+', '.join('–' if h is None else str(h) for h in earliest)+' |')
        print(mode,bits,report,earliest)
    text=Path(__file__).with_name('Interior.md').read_text()
    assert [s for s in text.splitlines() if s.startswith(('| neural','| analytic','| base'))]==summaries+firsts
    assert 'primary criterion failed' in text and 'Only 5 of 16' in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
