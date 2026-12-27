"""A fixed segment of shared storm weights under both coverage policies."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from witness_coverage import inputs,score,mixture,replay,close,read


def main():
    with redirect_stdout(StringIO()):
        data,t,weights=inputs()
    fitted=read('coverage-feasible-registered.txt')
    assert fitted[0][0]=='pass'
    start=weights['original']
    end=np.array(fitted[5][1:],float)
    assert end.shape==start.shape==(164,) and end.min()>=0 and end.max()<=1
    prior=read('witness-coverage.txt')
    for label in ['original','byte']:
        found=[]
        def table(j):
            w=((100-j)*start+j*end)/100
            if j==0:
                w=start
            if j==100:
                w=end
            return w if label=='original' else np.floor(255*w+.5)/255
        for g in ['fixed','predicted']:
            coarse=data['coarse',g]
            threshold=(score(coarse[:,:2],t)+score(coarse[:,2:],t))/2-1e-9
            pred=data['fit',g]
            matches=[]
            for j in range(101):
                w=table(j)
                values=score(mixture(pred,w),t)
                if j==0:
                    row,=[r for r in prior if r[:2]==[label,g] and len(r)==8]
                    close(values,np.array(row[2:],float))
                if j==100 and g=='predicted':
                    row,=[r for r in fitted if r[0]==label]
                    close(values,np.array(row[1:7],float))
                if (threshold-values).min()>=1e-11:
                    matches.append(j)
            found.append(set(matches))
        common=sorted(found[0]&found[1])
        for g,subset in zip(['fixed','predicted','both'],[*found,common],strict=True):
            print(label,g,len(subset),','.join(map(str,sorted(subset))) or '-')
        if common:
            w=table(common[0])
            for g in ['fixed','predicted']:
                p=data['fit',g]
                scalar=replay(p.transpose(1,0,2,3),t,w)
                close(scalar,score(mixture(p,w),t))
                print(label,'first',common[0],g,*(f'{x:.16f}' for x in scalar))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
