"""Forecast window signatures and uniform-query decision counts."""
import numpy as np


def windows(m,w):
    if m<=64:
        return range(m-w)
    return sorted({0,(m-1-w)//2,m-1-w})


def widths(m):
    return range(1,m) if m<=64 else [1,2,3]+[2**i-1 for i in range(3,m.bit_length())]


def optimum(m,k):
    q,r = divmod(m,k)
    return (k-r)*(q*q//4)+r*((q+1)**2//4)


def main():
    for m in (16,64,256,1024):
        state = np.arange(m)[:,None]
        for w in widths(m):
            failures = 0
            starts = windows(m,w)
            for start in starts:
                answer = state>start+np.arange(w)
                # Pack each row to count distinct complete answer patterns.
                signatures = np.unique(np.packbits(answer,axis=1),axis=0)
                assert len(signatures)==w+1
                label = np.clip(state-start,0,w)
                failures += int(np.sum((label>np.arange(w))!=answer))
            print('window',m,w,len(starts),w+1,w.bit_length(),failures)
        budgets = {2**j for j in range(m.bit_length())}
        if m==1024:
            budgets.add(14)
        for k in sorted(budgets):
            wrong = 0
            for block in np.array_split(np.arange(m),k):
                centre = block[len(block)//2]
                wrong += int(abs(block-centre).sum())
            assert wrong==optimum(m,k)
            print('uniform',m,k,wrong)


if __name__=='__main__':
    main()
