"""Rebuild the forward report from explicit attainable readings."""
from pathlib import Path
from test_anchor_phase import edge_sets
from anchor_phase import phase_codes


def main():
    rows = iter(Path(__file__).with_name('anchor-forward.txt').read_text().splitlines()[1:])
    for mode in ('neural','reference'):
        lists = {'baseline':(5,13),'specific':(6,8,9,10,16) if mode=='neural' else (6,8,10,15),
                 'union':(6,8,9,10,15,16),'all':tuple(range(17))}
        scores = {k:[] for k in lists}
        first = {}
        for seed in range(133,261):
            q,d = phase_codes(mode,seed)
            edges = list(edge_sets(q))  # checks same-site recovery and labels
            for name,levels in lists.items():
                remain = [(a,b) for a,b,separation in edges if separation.isdisjoint(levels)]
                scores[name].append(len(remain))
                if remain and name not in first:
                    first[name] = seed,*remain[0]
            assert next(rows).split()==[mode,*map(str,[seed,d,0,len(edges),*(x[-1] for x in scores.values())])]
        assert next(rows)==f'label {mode} 128'
        for name,values in scores.items():
            ordered = sorted(values)
            med = sum(ordered[63:65])/2
            assert next(rows).split()==['summary',mode,name,*map(str,[values.count(0),med,max(values),133+values.index(max(values))])]
            line = next(rows).split()
            assert line[:3]==['first',mode,name]
            if name not in first:
                assert line[3:]==['none']
                continue
            seed,a,b,i,j,*codes = map(int,line[3:])
            assert (seed,a,b)==first[name] and i!=j
            q,_ = phase_codes(mode,seed)
            levels = lists[name]
            n = len(levels)+1
            assert len(codes)==3*n
            assert codes[:2*n]==[*q[a,[*levels,i]],*q[b,[*levels,j]]]
            for x,y,z in zip(codes[:n],codes[n:2*n],codes[2*n:],strict=True):
                assert 0<=z<=255 and z in set(range(x-1,x+2))&set(range(y-1,y+2))
        for a,b in [('specific','baseline'),('union','specific')]:
            signs = [(x>y)-(x<y) for x,y in zip(scores[a],scores[b],strict=True)]
            assert next(rows).split()==['paired',mode,a,b,*[str(signs.count(t)) for t in (-1,0,1)]]
    assert not list(rows)
    print('PASS 256 phase rows, complete transcripts, summaries and paired counts')


if __name__=='__main__':
    main()
