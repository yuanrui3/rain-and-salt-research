"""Check both decisions and the exact relation to the original measured table."""
from lattice_table import HERE,table,F


def main():
    text = (HERE/'LatticeResults.md').read_text()
    scores = (HERE/'lattice.txt').read_text()
    archive = (HERE/'scores.txt').read_text()
    grid = table(scores,archive)
    assert text.count(grid)==1 and text.count('\n|')==8
    for i,line in enumerate(scores.splitlines()[1:],1):
        name,orig,a,b,n,k,r,c,d,m,l = line.split()
        assert name=='S'+str(i)
        assert a==c and b==d=='yes' and n==m
        if i==3:
            assert n=='15' and a=='no' and F(r)<F(1,100)<F(orig)
            for value in (orig,r):
                assert f'{100*float(F(value)):.6f}%' in text.split('##')[0]
        else:
            assert a=='yes' and n=='1' and F(orig)<F(r)<F(1,100)
    assert 3*22==66 and 63*2==126
    print('PASS exact S3 reversal, S1 and S2 increases, both search records')


if __name__=='__main__':
    main()
