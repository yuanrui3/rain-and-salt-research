"""Matched lamp directions at the single-sweep measurement budget."""
from pathlib import Path
import runpy
import numpy as np
from preview_light import setup,images,compare,close
from pond_delay import short,stats

HERE = Path(__file__).resolve().parent


def scores(x,y):
    base,fwd,rev,fr,rf,avg = compare(x,y)
    close((fwd+rev)/2,avg)
    def norm(z):
        return np.mean(z*z,axis=(1,2))
    out = np.stack([norm(v-base) for v in (fwd,rev,fr,rf,avg)])
    np.testing.assert_allclose((out[0]+out[1])/2,out[4]+norm(fwd-rev)/4,atol=1e-22,rtol=1e-9)
    return out


def main():
    data,e,gate = setup()
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    humid = np.argsort(np.argsort(-e[::2,9],kind='stable'))<82
    assert humid.sum()==82
    archive = (HERE/'pond-delay.txt').read_text().splitlines()
    print('policy frost direction comparator humid dry shuffled low high short_WTL long_WTL')
    names = ['FF','RR','FR','RF','average']
    for model,label,a,b in data:
        if model!='learned':
            continue
        left,right = [images(v,e,gate,shade) for v in (a,b)]
        for mode in ('byte','raw'):
            x,y = left[mode],right[mode]
            xs,ys = [short(v,e,gate,shade,mode,w[2]) for v,w in ((a,x),(b,y))]
            values = np.stack([scores(xs,ys),scores(x,y)],axis=-1)
            for j,name in enumerate(names):
                result = np.sqrt(stats(values[j],humid))
                if j>=2:
                    row, = [r.split() for r in archive if r.startswith(f'{label} {mode} {name} ')]
                    np.testing.assert_allclose(result,np.array(row[3:8],float),rtol=1e-9,atol=1e-15)
                print(label,mode,name,'rms',*[f'{v:.10e}' for v in result],'-','-')
            for i in (0,1):
                for j in (2,3,4):
                    gap = values[i]-values[j]
                    counts = []
                    for v in gap.T:
                        a1,b1 = (v < -1e-24).sum(),(v>1e-24).sum()
                        counts.append(f'{a1}/{164-a1-b1}/{b1}')
                    print(label,mode,names[i],names[j],*[f'{v:.10e}' for v in stats(gap,humid)],*counts)


if __name__=='__main__':
    main()
