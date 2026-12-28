"""Check all metadata counts against the two source reports."""
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    data = {}
    for row in (HERE/'rank-group.txt').read_text().splitlines()[1:]:
        fields = row.split()
        if fields[0]=='summary':
            continue
        t,s,n,*flags = map(int,fields[:7])
        assert sum(flags)==n
        assert n==(128000 if t<0 else 156672 if s<0 else 87040)
        if fields[7]=='impossible':
            assert fields[-2:]==['47','426']
            size = None
        else:
            size = int(fields[7])
            assert len(fields[9:])==size and int(fields[8])==size+1
        data[t,s] = size
    assert len(data)==23
    assert [data[-1,s] for s in range(3)]==[7,None,9]
    assert [data[t,-1] for t in range(5)]==[11,None,None,None,12]
    assert Counter(data[t,s] for t in range(5) for s in range(3))=={7:5,8:1,9:4,11:1,12:1,None:3}
    results = [line.split() for line in (HERE/'rank-bit.txt').read_text().splitlines()[1:]]
    assert results[0][2]=='impossible'
    assert [int(r[2]) for r in results[1:]]==[data[4,-1],data[-1,2],data[4,2],11,7]
    for name,total,k,count,bits,padded,*p in results[1:]:
        width = dict(time_bit=1,schedule_bit=1,both=2,time=3,schedule=2)[name]
        assert len(p)==int(k) and 8*int(k)+width==int(bits)
        assert (int(bits)+7)//8==int(padded)
    text = (HERE.parent/'PAPER.md').read_text()
    for claim in ['128,000 timed comparisons with equal labels','one-step schedule required seven',
                  'continuous replay required nine','four-step schedule left some histories indistinguishable']:
        assert claim in text
    print('PASS fixed partitions and all 23 matched-cost controls')


if __name__=='__main__':
    main()
