"""Count necessary displaced boundary intervals using reported enclosures only."""
from fractions import Fraction as F
from math import ceil
from pathlib import Path

def parse(path):
    rows={}
    for line in path.read_text().split('## First maximizing segment')[0].splitlines():
        if not line.startswith('| '):continue
        cells=[x.strip() for x in line[1:-1].split('|')]
        if len(cells)!=7 or not cells[4].isdigit():continue
        name=cells[0]
        if name in ('Edges 48','Both 48') and cells[2]!='0':
            raise ValueError('check distinct 48-bit boundaries')
        if name in ('Ideal','Heats 48') and int(cells[4])>2:
            raise ValueError('passing baseline required')
        bounds=cells[-1].strip('[]').split(', ')
        lo,hi=F(bounds[0]),F(bounds[-1])
        if not 0<=lo<=hi<=1 or name in rows:raise ValueError('invalid row')
        rows[name]=(lo,hi)
    if len(rows)!=13:raise ValueError('missing report rows')
    return rows

def bounds(old,new,p):
    grid=2**p-1
    limit=F(27216,2*grid)
    lo=new[0]-old[1]
    hi=new[1]-old[0]
    if not 0<lo<=hi<=limit:raise ValueError('unexpected signed gap')
    n=ceil(2*grid*lo)
    assert F(n-1,2*grid)<lo<=F(n,2*grid)
    return n,lo,hi,limit

def report(path,document=None):
    rows=parse(path)
    result=[]
    for p in (16,24,32,48):
        numbers=[bounds(rows[a],rows[b],p)[0] for a,b in
                 [('Ideal',f'Edges {p}'),(f'Heats {p}',f'Both {p}')]]
        result.append(f'| {p} | {numbers[0]:,} | {numbers[1]:,} |')
    if document is not None:
        shown=[line for line in document.read_text().splitlines()
               if line.startswith('| ') and line[2:3].isdigit()]
        if result!=shown:
            raise ValueError('boundary counts disagree with the report')
        if result[-1]!='| 48 | 10,609 | 10,609 |':
            raise ValueError('review the 48-bit example')
    print('\n'.join(result))

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    report(here/'Results.md',here/'EdgeCount.md')
