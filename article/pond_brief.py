"""Direction of matched changes across the published feature grid."""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
from hashlib import sha256
from itertools import combinations
import sys

HERE=Path(__file__).resolve().parent
PLAN='0bc24cd865e294e22723d285acfa5c949fb685a0f7a5086da4a8b59a74a480bb'
SEEDS=range(18024,18040)
FOLDS=range(4)
HEADER='seed partition ice byte_rough byte_normal continuous_rough continuous_normal contrast_error main_error both_error'
METRICS=['Thickness drift','Thickness error','Roughness drift','Normal drift']

def direction(x):
    return int(x>D('1e-9'))-int(x<D('-1e-9'))

def parse(lines):
    assert lines[0]==HEADER
    coarse,=[D(r.split()[1]) for r in lines if r.startswith('coarse ')]
    grid={}
    for line in lines[1:65]:
        i,j,*cells=line.split()
        key=int(i),int(j)
        assert key not in grid and key[0] in SEEDS and key[1] in FOLDS
        values=list(map(D,cells))
        assert len(values)==8 and all(v.is_finite() for v in values)
        ice,r,n,_,_,err,a,b=values
        assert abs(b-a-err)<=D('2e-12') and min(a,b)>coarse
        grid[key]=tuple(map(direction,(ice,err,r,n)))
    assert len(grid)==64 and lines[65].startswith('joint ')
    return grid

def report(g):
    def joint(i,j):
        x,_,a,b=g[i,j]
        return x<0<a and b>0
    def pairs(groups):
        flags=[a!=b for values in groups for a,b in combinations(values,2)]
        return sum(flags),len(flags)
    rows=[[joint(i,j) for j in FOLDS] for i in SEEDS]
    counts=Counter(map(sum,rows))
    for k,title in enumerate(METRICS):
        c=Counter(v[k] for v in g.values())
        print(title,*[c[j] for j in (-1,0,1)])
    print('partitions',*map(sum,zip(*rows)))
    print('histogram',*[counts[i] for i in range(5)])
    print('mixed',sum(counts[i] for i in (1,2,3)))
    print('change partition',*pairs(rows))
    print('change draw',*pairs(zip(*rows)))

def plot(g):
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="530" viewBox="0 0 1080 530" role="img" aria-labelledby="title desc">',
         '<title id="title">How changing the fit affects the comparison</title>',
         '<desc id="desc">Four rows of training partitions for each quantity, with sixteen feature draws per row. Thickness drift decreases throughout. Shading changes in both directions. Arrows show direction only.</desc>',
         '<rect width="1080" height="530" fill="#faf9f4"/>']
    def label(x,y,msg,size=16,bold=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-weight="{bold}" font-size="{size}" text-anchor="{anchor}" fill="#19313b">{msg}</text>')
    label(30,40,'What changes when the penalty increases?',28,700)
    label(30,70,'Each column uses one feature draw. Rows 0–3 change the training partition. Each panel uses the same storms.',17)
    def mark(x,y,d,attrs=''):
        color={-1:'#086d70',0:'#59616b',1:'#b74920'}[d]
        path={-1:'M-6 -3 L0 4 L6 -3',1:'M-6 3 L0 -4 L6 3',0:'M-6 0 H6'}[d]
        out.append(f'<g transform="translate({x} {y})"{attrs}><rect x="-13" y="-11" width="26" height="22" rx="3" fill="{color}"/><path d="{path}" fill="none" stroke="white" stroke-width="2.6" stroke-linecap="round"/></g>')
    for k,name in enumerate(METRICS):
        x,y=70+520*(k%2),112+185*(k//2)
        label(x-35,y,name,20,700)
        for i in SEEDS:
            h=x+29*(i-18024)
            label(h,y+26,str(i%100),14,400,'middle')
            for j in FOLDS:
                v=y+48+25*j
                if i==18024:
                    label(x-31,v+5,str(j),15,600,'middle')
                mark(h,v,g[i,j][k],f' id="m{k}-{i}-{j}"')
    for x,d,msg in [(47,-1,'Lower'),(169,1,'Higher'),(297,0,'Tie')]:
        mark(x,475,d)
        label(x+23,481,msg,17,600)
    label(425,481,'Column labels show the last two digits of seeds 18024–18039.',16)
    label(30,512,'Drift and error refer to the wet-first minus dry-first contrast. Both shading panels use eight-bit frost.',16)
    return '\n'.join(out+['</svg>'])

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'PondBriefPlan.md').read_bytes()).hexdigest()==PLAN
    grid=parse((HERE.parent/'fold-choice/feature-draw.txt').read_text().splitlines())
    if sys.argv[1:]==['--svg']:
        print(plot(grid))
    else:
        assert len(sys.argv)==1
        report(grid)
