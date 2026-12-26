"""Cross-check the working paper against the separate restart reports."""
from decimal import Decimal as D
from pathlib import Path


def rows(text):
    return [[cell.strip() for cell in line.strip('|').split('|')]
            for line in text.splitlines() if line.startswith('| ')]


def check(paper,baseline,material,continuous,heat,trace):
    early,late = rows(baseline),rows(material)
    for name,minute in [('Mild then strong',63),('Strong then mild',51)]:
        cases = [r for r in early if r[0]==name and len(r)==7 and '.' not in r[1]]
        assert len(cases)==2 and all(int(r[2])==60*minute<int(r[3]) for r in cases)
    assert 'at 63 minutes in that history and 51 minutes' in paper
    def one(table,key,size):
        row, = [r for r in table if r[:len(key)]==key and len(r)==size]
        return row
    both = []
    for solver in ('Exact','10 s'):
        for kind in ('Byte','Continuous'):
            r = one(late,[solver,kind],11)
            assert r[5:7]==r[7:9]==r[9:11] and int(r[9])==min(map(int,r[2:4]))
            if kind=='Byte':
                both.append((int(r[9]),int(r[10])))
            else:
                assert f'first separated at {int(r[9]):,} seconds' in paper
    (a,n),(b,m) = both
    assert f'at {a:,} seconds under continuous dynamics and {b:,} seconds under ten-second stepping' in paper
    assert f'at {n} and {m} of the 721 observations' in paper
    for channel,label in [('Normal','Normal chord'),('Roughness','Roughness')]:
        r = one(late,['Exact','Byte',channel],7)
        assert abs(D(r[3])-2*D(r[4]))<=D('0.000000002')
        assert f'{label} error across 16 registered sites is at least {D(r[4]):.6f} RMS' in paper
    def percentage(policy):
        r = one(rows(continuous),['10',policy],7)
        assert abs(D(r[2])+D(r[3])-D(r[4]))<=D('0.000000002')
        if policy=='Clock':
            assert D(r[3])==0
        if policy=='Repeat':
            assert D(r[3])>D(r[2])
        return 100*D(r[4])
    once,repeat,clock = map(percentage,('Once','Repeat','Clock'))
    assert f'on {once:.4f}% of its length' in paper
    assert f'on {repeat:.4f}%, an increase of {repeat-once:.4f} percentage points' in paper
    assert f'on {clock:.3f}% of the interval, all early' in paper
    assert 'numerical separation only' in paper and 'uniform weighting of initial heat' in paper


    for kind in ('Byte','Continuous'):
        changed = [int(one(rows(heat),['45247',kind,h],6)[-1]) for h in ('Mild','Strong')]
        if kind=='Byte':
            assert changed==[1,0] and 'one of 721 observations' in paper
        else:
            assert f'{changed[0]} and {changed[1]} observations' in paper
        for n in ('45247','16','1'):
            r = one([row for row in rows(heat) if row[2] not in ('Mild','Strong')],[n,kind],6)
            assert r[3]==r[5]==('above' if n=='1' else 'below')
            if n=='45247':
                assert max(D(r[2]),D(r[4]))<D('.0001')
    counts = []
    for name in ('Coverage','Frost','Joint'):
        r = one(rows(trace),[name],6)
        count = int(r[2])
        counts.append(count)
        assert count==int(r[1])+1 and 45247-count==int(r[3])
        assert (count-1).bit_length()==int(r[4])
        assert f'{count:,}' in paper
    assert counts[0]+counts[1]-1==counts[2]
    assert f'{counts[2]-45247:,} more' in paper and '17 bits' in paper


def run(folder):
    docs = [p.read_text() for p in (folder.parent/'PAPER.md',folder/'RestartResults.md',
                                    folder/'RestartMaterialResults.md',folder/'ContinuousSaveResults.md',
                                    folder/'HeatMaterialResults.md',folder/'TraceCapacityResults.md')]
    check(*docs)
    for i,token in [(0,'4,010'),(0,'0.001721'),(0,'1.2466'),(0,'numerical separation only'),
                    (1,'| 3780 |'),(2,'| 4010 |'),(2,'0.000307928'),(3,'0.003589717'),
                    (4,'0.000073'),(5,'95333'),(0,'95,333'),(0,'235 and 328')]:
        altered = docs.copy()
        assert token in docs[i]
        altered[i] = docs[i].replace(token,'99')
        try:
            check(*altered)
        except (AssertionError,ValueError):
            continue
        raise AssertionError(token)
    print('Restart claims matched and twelve altered inputs rejected')


if __name__=='__main__':
    run(Path(__file__).resolve().parent)
