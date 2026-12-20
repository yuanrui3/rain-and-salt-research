"""Draw the repeated comparison and compute reported shifts from archived fits."""
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def quantities():
    weather = [s.split() for s in (HERE/'weather.txt').read_text().splitlines()]
    n = int(weather[0][1])
    counts, = [s.split()[3:] for s in (HERE.parent/'observations'/'results.txt').read_text().splitlines()
               if s.startswith('By common minutes ')]
    by_length = dict(tuple(map(int,f.split('='))) for f in counts)
    assert sum(by_length.values()) == n and by_length[40]==43
    def drift(method,channel):
        value, = [D(row[-1]) for row in weather if row[:3]==['modes',method,channel]]
        return value
    change = [100*(drift('both',c)/drift('main',c)-1) for c in ('ice','rough','normal')]
    return n,[f'{d:+.1f}%'.replace('-', '−') for d in change]


def diagram():
    n,changes = quantities()
    svg = ET.Element('svg',width='1060',height='511',viewBox='0 0 1060 511',
                     role='img',xmlns='http://www.w3.org/2000/svg')
    ink,sub,rule = '#123448','#435f6c','#cadae0'
    wet,dry,accent = '#086c75','#88511b','#803c63'
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def label(x,y,msg,size=16,anchor='start',colour=ink,bold=False):
        draw('text',x=x,y=y,font_size=size,text_anchor=anchor,fill=colour,
             font_weight='bold' if bold else 'normal',font_family='Arial, sans-serif').text=msg
    def line(x1,y1,x2,y2,c=rule,w=1):
        draw('line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=c,stroke_width=w)
    draw('title').text='Two weather histories, two solver schedules'
    draw('desc').text=('Wet-first and dry-first histories each enter a 40-minute common block. '
        'Move one update from minute 8 to minute 32. Subtract dry from wet at the end '
        'of each schedule and compare those differences. Changes in RMS drift over all '
        f'{n} pairs were {changes[0]} for thickness, {changes[1]} for roughness and '
        f'{changes[2]} for normals.')
    draw('rect',width=1060,height=511,fill='#f8faf9')
    label(32,42,'Does moving one update change the effect of earlier weather?',26,bold=True)
    label(32,73,'Each row starts from its own reference state. Both columns use the same 40 minutes of weather.',17,colour=sub)
    label(32,124,'Earlier weather',16,bold=True)
    for j,(a,b) in enumerate((('Wet','Dry'),('Dry','Wet'))):
        y = 173+66*j
        for i,text in enumerate((a,b)):
            x = 32+94*i
            draw('rect',x=x,y=y-19,width=76,height=38,rx=5,fill=wet if text=='Wet' else dry)
            label(x+38,y+6,text,16,'middle','white',True)
        label(117,y+6,'→',17,'middle',ink)
    for i,minute in enumerate((8,32)):
        x = 267+405*i
        label(x,124,('Early update','Late update')[i],18,bold=True)
        split = x+8*minute
        for j in range(2):
            y = 173+66*j
            line(x,y,x+320,y,rule,9)
            draw('circle',cx=x,cy=y,r=6,fill=ink)
            draw('circle',cx=x+320,cy=y,r=7,fill=ink)
            draw('rect',x=split-4,y=y-11,width=8,height=22,rx=2,fill=accent)
        for minute_tick in (0,minute,40):
            label(x+8*minute_tick,153,str(minute_tick),14,'middle',accent if minute_tick==minute else sub)
        label(x+160,209,f'{minute} min  +  {40-minute} min',15,'middle',sub)
        line(x+320,186,x+320,225,ink)
        draw('circle',cx=x+320,cy=206,r=11,fill=ink)
        label(x+320,212,'−',18,'middle','white',True)
        label(x+160,284,'Wet-first endpoint  −  dry-first endpoint',16,'middle',ink,True)
    line(630,104,630,296)
    draw('rect',x=32,y=308,width=996,height=48,rx=5,fill='#e3eeee')
    label(530,339,'Drift  =  response with late update  −  response with early update',20,'middle',ink,True)
    label(32,392,f'Change in RMS drift across all {n} pairs when the interaction weight rose from 1 to 9',18,bold=True)
    for i,(name,change) in enumerate(zip(('Thickness','Roughness','Normal'),changes)):
        x = 32+338*i
        label(x,440,name,17)
        label(x+124,442,change,30,colour=ink,bold=True)
    label(32,486,'Synthetic pond study across five durations. Material results use eight-bit frost and reference coverage.',16,colour=sub)
    return ET.tostring(svg,encoding='unicode')


if __name__ == '__main__':
    print(diagram())
