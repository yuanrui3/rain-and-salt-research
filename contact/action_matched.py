"""Compare the same candidate sites across both materials."""
from pathlib import Path
from math import prod,dist
from fractions import Fraction as F
from collections import Counter
from anchor_action import effects,phase_codes
from action_risk import close,independent,ACTIONS,CHANNELS

PAIRS = [('neural',251,159,161,9,8),('reference',142,68,81,5,6),('reference',251,190,192,8,7)]


def evaluate(pair,mode,full,archive):
    origin,seed,s,t,i,j = pair
    q,_ = phase_codes(mode,seed)
    a,b = int(q[s,i]),int(q[t,j])
    calibrations = list(zip(q[s].tolist(),q[t].tolist(),strict=True))
    coords = (calibrations if full else [])+[(a,b)]
    n = prod(max(0,3-abs(u-v)) for u,v in coords)
    assert n==prod(len(set(range(u-1,u+2))&set(range(v-1,v+2))) for u,v in coords)
    h = F(n,2*3**len(coords))
    print('codes',mode,a,b,sum(abs(u-v)>2 for u,v in calibrations),n,h)
    worlds = []
    for site,level in [(s,i),(t,j)]:
        y = effects(mode,seed,site,level)
        for row,x in zip(y,independent(mode,seed,site,level),strict=True):
            assert max(abs(u-v) for u,v in zip(row,[x[0],x[4],*x[1:4]],strict=True))<=1e-12
        worlds.append(y)
    out = {}
    for action,x,y in zip(ACTIONS,*worlds,strict=True):
        for ch,sl in zip(CHANNELS,[slice(0,1),slice(1,2),slice(2,5)],strict=True):
            square = dist(x[sl],y[sl])**2
            risk = float(h)*square/2
            if mode==origin and full:
                assert close(risk,archive[mode+str(seed),action,ch])
            print('score',mode,action,ch,*(f'{v:.12e}' for v in (square,risk,square/4)))
            out[action,ch] = risk,square/4
    return h,out


def main():
    rows = (Path(__file__).parent/'action-risk.txt').read_text().splitlines()
    archive = {tuple(r[3:6]):float(r[-1]) for r in map(str.split,rows) if r[:3]==['loss','1/2','2']}
    assert len(archive)==36
    for setting in ('target','full'):
        counts = {c:Counter() for c in CHANNELS}
        first = None
        for pair in PAIRS:
            print('case',setting,*pair)
            (h,a),(g,b) = [evaluate(pair,m,setting=='full',archive) for m in ('neural','reference')]
            print('separated',int(h==0),int(g==0))
            for key,(x,u) in a.items():
                y,v = b[key]
                for label,l,r in [('actual',x,y),('equal',u,v)]:
                    result = ('id_tie' if h==g else 'loss_tie' if close(l,r)
                              else 'reverse' if (h<g)!=(l<r) else 'agree')
                    counts[key[1]][label,result] += 1
                    if label=='actual' and result=='reverse' and first is None:
                        first = (pair,key,h,g,f'{l:.12e}',f'{r:.12e}')
        for c,row in counts.items():
            for label in ('actual','equal'):
                nums = [row[label,k] for k in ('id_tie','loss_tie','reverse','agree')]
                assert sum(nums)==12
                print('count',setting,c,label,*nums)
        print('first',setting,first)


if __name__=='__main__':
    main()
