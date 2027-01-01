"""Count exact area comparisons by radial bins and integer angular slots."""
from fractions import Fraction as F


def check():
    caps=(F(39,100),F(61,100))
    def group(i,j):
        return (2*j+i%2)%16>=8
    bins=[(F(2*i+1,8),F(16*i+2*(j%8)+1,64),group(i,j))
          for i in range(4) for j in range(16)]
    def mask(k,t):
        return tuple(row[k]<t for row in bins)
    assert mask(0,caps[0])==mask(0,caps[1])
    assert [[sum(mask(k,t)) for t in caps] for k in range(2)]==[[32,32],[24,40]]
    assert all(sum(row[k]==u for row in bins)==count for k,count in ((0,16),(1,2))
               for u in {row[k] for row in bins})
    assert [sum(row[2] and row[k]<F(13,100) for row in bins) for k in range(2)]==[8,0]
    print('PASS identical coarse masks, different paired counts, mixed-sector reversal')


if __name__=='__main__':
    assert __debug__
    check()
