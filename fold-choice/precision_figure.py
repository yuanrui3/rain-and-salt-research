"""Post hoc comparison across storage precision using only the frozen rows."""
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
NAMES = ('ice','byte_rough','byte_normal','continuous_rough','continuous_normal')


def read(lines):
    rows = {}
    for i in range(33):
        group = [s.split() for s in lines[1+i*5:6+i*5]]
        assert [s[2] for s in group] == list(NAMES)
        assert len({s[1] for s in group}) == 1
        values = []
        for j,_,_,a,b,d,flag in group:
            assert int(j)==i and float(b)-float(a)==float(d)
            assert abs(float(d)) > 1e-9 and flag == ('H' if float(d)>0 else 'L')
            values.append(float(d)*1e6)
        rows[i] = values
    assert len(lines)==166
    return rows


def changes(row):
    return sum(row[k]*row[k+2] < 0 for k in (1,2))


def figure(rows):
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='1140',height='688',
                      viewBox='0 0 1140 688',role='img')
    ET.SubElement(root,'title').text = 'How the same 32 training splits respond to frost rounding'
    ET.SubElement(root,'desc').text = ('All columns show lower thickness drift at the higher penalty. '
        'Moving from continuous to eight-bit frost reverses both material comparisons in eleven '
        'splits and one comparison in two others. The original split is separate.')
    ink,grey,line,low,high = '#153342','#496275','#99adb4','#006859','#ac4621'
    def node(tag,**kw):
        return ET.SubElement(root,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})
    def text(x,y,value,size=15,col=ink,bold=False,align='start'):
        node('text',x=x,y=y,fill=col,font_family='Arial, sans-serif',font_size=size,
             text_anchor=align,font_weight='bold' if bold else 'normal').text=str(value)
    node('rect',width=1140,height=688,fill='#fcfbf7')
    text(27,38,'Rounding reversed both material comparisons in 11 of 32 splits',25,bold=True)
    text(27,68,'Every split uses the same 164 storm pairs. Bars show RMS drift at the higher penalty minus RMS drift at the lower penalty.',16,grey)
    text(27,101,'↓ Less drift',17,low,True)
    text(163,101,'↑ More drift',17,high,True)
    text(333,101,'Each row has its own scale, in millionths of the indicated quantity.',16,grey)
    order = sorted(range(1,33),key=lambda i:(changes(rows[i]),rows[i][1],i))
    center = {0:249}
    left = 295
    for count,title in enumerate(['Same signs','One flips','Both flip']):
        ids = [i for i in order if changes(rows[i])==count]
        assert len(ids) == [19,2,11][count]
        width = 25*len(ids)
        node('rect',x=left,y=149,width=width,height=481,fill=['#eff3f1','#ece6f4','#fbecdf'][count])
        text(left+width/2,139,title,14,ink,True,'middle')
        for j,i in enumerate(ids):
            center[i] = left+12.5+25*j
        left += width+13
    text(249,139,'Original',14,ink,True,'middle')
    node('rect',x=228,y=149,width=42,height=481,fill='#e5eaee')
    for i,x in center.items():
        text(x,169,i,13,ink,True,'middle')
    text(27,169,'Split ID',15,grey)
    labels = [('Thickness','mm',150),('Roughness','eight-bit frost',200),
              ('Shading normal','eight-bit frost',30),('Roughness','continuous frost',40),
              ('Shading normal','continuous frost',7)]
    for j,(name,units,limit) in enumerate(labels):
        y = 221+91*j
        text(27,y-3,name,16,ink,True)
        text(27,y+17,units,14,grey)
        text(215,y-32,'+'+str(limit),13,grey,False,'end')
        text(215,y+40,'−'+str(limit),13,grey,False,'end')
        node('line',x1=222,x2=1124,y1=y,y2=y,stroke=line)
        for i,x in center.items():
            val = rows[i][j]
            assert abs(val) <= limit
            h = abs(val)*36/limit
            bar = node('rect',id=f'b{i}_{j}',x=x-7,y=f'{y-h if val>0 else y:.6f}',
                       width=14,height=f'{h:.6f}',fill=high if val>0 else low)
            ET.SubElement(bar,'title').text = f'Split {i}, {name}, {units}, {val:+.5f} millionths'
    text(27,659,'Splits are grouped by the number of material signs that change with precision, then sorted by eight-bit roughness drift difference.',15,grey)
    return ET.tostring(root,encoding='unicode')


if __name__ == '__main__':
    print(figure(read((HERE/'scores.txt').read_text().splitlines())))
