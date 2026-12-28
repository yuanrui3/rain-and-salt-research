from pathlib import Path

root = Path(__file__).resolve().parent
report = (root/'SweepFolds.md').read_text()
global_rows = (root/'balanced-sweep.txt').read_text().splitlines()[1:]
table = (root/'sweep-folds.txt').read_text().splitlines()
assert table[0]=='pairs 164 folds 45 42 39 38 scalar endpoints 20'
assert len(table)==14
for line,original in zip(table[2:],global_rows,strict=True):
    p,a,m,n,yes,no,tie,l,h,w,status = line.split()
    u,v,z,lo,mean,hi,_ = original.split()
    assert (u,v,z)==(p,a,m) and n=='48' and tie=='0'
    assert float(lo)<=float(l)<=float(mean)<=float(h)<=float(hi)
    width = (float(h)-float(l))/(float(hi)-float(lo))
    assert abs(width-float(w))<1e-8 and width>.9999
    if p=='byte' and m=='squared_drift':
        assert (yes,no,status)==('48','0','yes') and float(l)<0<float(h)
        assert f'| {a} | −{-float(l)*1e9:.3f} to {float(h)*1e9:.3f} | 48 of 48 |' in report
    else:
        assert (yes,no,status)==('0','48','no') and float(l)>0
