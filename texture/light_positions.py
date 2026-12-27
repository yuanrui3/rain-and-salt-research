"""Display each of the 144 predeclared comparisons exactly once."""
from decimal import Decimal as D
from pathlib import Path


def render():
    rows = Path(__file__).with_name('defrost_light.txt').read_text().splitlines()[1:]
    data = {}
    for line in rows:
        x,y,lamp,a,b,*rest = line.split()
        key = (int(x),int(y),lamp)
        assert key not in data
        difference = D(b)-D(a)
        data[key] = int(difference>D('1e-12'))-int(difference<D('-1e-12'))
    assert len(data)==144
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="520" viewBox="0 0 940 520">',
           '<title>Defrost response by lamp and compression block position</title>',
           '<desc>Each cell represents one test. Compact loss was higher in eleven overhead comparisons and five angled comparisons.</desc>',
           '<rect width="940" height="520" fill="#f9f8f4"/>']
    def label(x,y,t,size=15,bold=400,align='middle',color='#173450'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="Helvetica,Arial,sans-serif" font-weight="{bold}" font-size="{size}" fill="{color}">{t}</text>')
    label(28,35,'Smaller normal errors did not always mean smaller lighting errors',25,700,'start')
    label(28,63,'Every column uses one block position. Each row tests the same defrost response under a different lamp.',16,400,'start')
    label(29,113,'Lamp',16,600,'start')
    label(861,113,'Higher loss',15,600)
    for y in range(4):
        left=154+y*160
        label(left+72,96,f'Row {y}',15,600)
        for x in range(4):
            label(left+18+x*36,119,str(x),14)
    for index,lamp in enumerate(['Z']+[str(a)+b for a in (45,75) for b in ('+X','+Y','-X','-Y')]):
        top=130+index*33+7*(index>=1)+7*(index>=5)
        name='Overhead' if not index else lamp[:2]+'°   '+lamp[2:].replace('-','−')
        label(29,top+20,name,16,600 if not index else 400,'start')
        losses=0
        for y in range(4):
            for x in range(4):
                a=data[x,y,lamp]
                losses+=a==1
                color={1:'#a73d1f',-1:'#b3deda',0:'#d1d1ce'}[a]
                left=156+y*160+x*36
                out.append(f'<rect x="{left}" y="{top}" width="32" height="28" rx="3" fill="{color}"/>')
                if a==1:
                    label(left+16,top+20,'+',18,700,color='#ffffff')
        label(861,top+20,f'{losses} / 16',16,600)
    label(28,474,'Orange (+) = higher loss for the compact encoding. Teal = lower loss. There were no ties.',16,600,'start')
    label(28,500,'Angles are measured from vertical. Colors show direction only. All comparisons reuse the same synthetic nights.',15,400,'start')
    out.append('</svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    print(render(),end='')
