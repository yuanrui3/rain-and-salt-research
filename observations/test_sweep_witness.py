from pathlib import Path

root = Path(__file__).resolve().parent
header,lo,hi = (root/'sweep-witness.txt').read_text().splitlines()
article = (root/'SweepWitness.md').read_text()
control, = [s.split() for s in (root/'balanced-sweep.txt').read_text().splitlines()
            if s.startswith('byte coarse squared_drift ')]
for line,label,title,col in [(lo,'low','Minimum',3),(hi,'high','Maximum',5)]:
    name,*counts,x,y,z,assignment = line.split()
    assert name==label and len(assignment)==164 and len(counts)==4
    for i,n in enumerate(counts):
        assert assignment.count(str(i))==int(n)==41
    values = list(map(float,(x,y,z)))
    assert abs(values[2]-float(control[col]))<1e-18
    assert values[1]>1e-18
    assert all((1 if name=='high' else -1)*values[i]>1e-18 for i in (0,2))
    assert article.count('| '+title+' | '+' | '.join(f'{v*1e9:.3f}' for v in values)+' |')==1
