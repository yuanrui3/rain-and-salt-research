"""All pairwise orderings from the equal-budget sweep, smaller is better."""
from pathlib import Path
from itertools import combinations


def main():
    labels = ['24','8/8/8','12/6/6','16/4/4','20/2/2']
    data = {}
    for line in Path(__file__).with_name('probe-scale.txt').read_text().splitlines()[1:]:
        mode,e,tag,_,*cols = line.split()
        if mode=='neural' and tag in labels:
            data[int(e),tag] = int(cols[3]),int(cols[5])
    assert len(data)==25
    print('first second region relation_at_0_1_2_4_8 strict_reversals_ignoring_ties')
    for a,b in combinations(labels,2):
        for i,region in enumerate(('near','global')):
            row = ''
            for e in (0,1,2,4,8):
                x,y = data[e,a][i],data[e,b][i]
                row += '<' if x<y else '>' if x>y else '='
            strict = row.replace('=','')
            print(a,b,region,row,sum(x!=y for x,y in zip(strict,strict[1:])))


if __name__=='__main__':
    main()
