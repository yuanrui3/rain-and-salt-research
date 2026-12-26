"""Synthetic histories with known order-specific errors across a complete grid."""
import numpy as np
from fractions import Fraction as F
import aligned_response as ar
from alignment_summary import summary
from check_alignment import verify,report
from test_aligned_response import refused


def scores(x,y):
    return np.array([(x*x+y*y)/8,(x-y)**2,x*x,y*y,(x*x+y*y)/2,(x+y)**2/4])


def planted(mode):
    rows,original,baseline = [],[],[]
    for j,o in enumerate(ar.GRID):
        for i,t in enumerate(ar.TILES):
            u,v = o
            k = (i+1)/128
            a = scores(k,k)
            b = scores(*{'better':(0,0),'worse':(2*k,2*k),
                          'mixed':(2*k,0) if j%2 else (0,2*k),
                          'tie':(k,k) if j==6 else (0,0),
                          'cross':(0,2*k) if j else (0,3*k)}[mode])
            z = scores(k/2,k/2)
            values = np.repeat(np.stack([a,b,z])[:,None],2,axis=1)
            if j==0:
                for name,val in zip(ar.NAMES[:2],(a,b),strict=True):
                    original.append(f'2 normal {t} {name} '+' '.join(map(str,val)))
            baseline.append(f'sites {u} {v} {t} {b[0]-a[0]} {b[1]-a[1]} 0')
            rows.append((t,o,values,(0,)*6))
    return rows,'\n'.join(original),'\n'.join(baseline)


def main():
    for mode,wins in [('better',16),('worse',0),('mixed',0),('tie',15),('cross',0)]:
        rows,corner,archive = planted(mode)
        old,baseline = ar.archived(corner,archive)
        raw = summary(*ar.audit(rows,old,baseline))
        _,_,counts,regions,worst,places = verify(raw)
        article = report(raw)
        assert ('**The compact encoding had lower' in article)==(wins==16)
        assert f'counts were {wins} lower' in article
        assert len([r for r in article.splitlines() if r.startswith('| ')])==12
        assert counts[F(1,2)][0]==wins
        if mode=='better':
            assert regions=={'lower':'[0,1]','higher':'empty'}
        if mode=='worse':
            assert regions=={'higher':'[0,1]','lower':'empty'}
        if mode=='mixed':
            assert regions['lower']=='empty' and counts[0]==counts[1]==(8,0,8)
        if mode=='tie':
            assert worst==0 and places==['2,1'] and counts[F(1,2)]==(15,1,0)
        if mode=='cross':
            assert regions['lower'].endswith(',1]') and regions['higher'].startswith('[0,')
    for bad in (rows[:-1],rows+rows[:1],[*rows[1:],rows[1]]):
        refused(lambda:ar.audit(bad,old,baseline))
    refused(lambda:ar.archived(corner+'\n'+corner,archive))
    refused(lambda:ar.archived(corner,archive+'\n'+archive))
    refused(lambda:ar.archived(corner,'\n'.join(archive.splitlines()[1:])))
    t,o,v,c = rows[-1]
    broken = v.copy()
    broken[0,1,1] += 1e-5
    refused(lambda:ar.audit(rows[:-1]+[(t,o,broken,c)],old,baseline))
    refused(lambda:ar.audit(rows[:-1]+[(t,o,v,(-1,)*6)],old,baseline))
    wrong = dict(old)
    wrong[t,'full'] = old[t,'full']+.01
    refused(lambda:ar.audit(rows,wrong,baseline))
    wrong = dict(baseline)
    wrong[o,t] = baseline[o,t]+.1
    refused(lambda:ar.audit(rows,old,wrong))
    lines = raw.splitlines()
    for j in (1,9,73,145,146,147,148,149,150,151,152):
        bad = list(lines)
        fields = bad[j].split()
        fields[5 if j<=145 else 1] = '7'
        bad[j] = ' '.join(fields)
        assert bad[j]!=lines[j]
        refused(lambda:verify('\n'.join(bad)))
    print('PASS five 128-pair grids, corner, archive, missing, duplicate, damaged path, repairs and 11 report edits')


if __name__=='__main__':
    main()
