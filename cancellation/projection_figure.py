"""A geometric reading guide for the archived two-second defrost comparison."""
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
from projection_report import rows

INK, SEA, CLAY, LIGHT = '#102f40', '#006a70', '#a33d20', '#d3dfdc'


def draw(raw):
    data = rows(raw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="576" viewBox="0 0 1060 576" role="img" aria-labelledby="name description">',
           '<title id="name">Opposing errors can still increase mean distance</title>',
           '<desc id="description">A projected error of four partly cancels an error of minus three. Four rows show probability lower bounds and separate magnitude fractions for a two-second synthetic replay. All four fractions lie below one half.</desc>',
           '<rect width="1060" height="576" fill="#fbfbf7"/>']
    def text(x,y,txt,size=16,color=INK,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(txt)}</text>')
    def line(x,y,u,v,color=LIGHT,w=1):
        out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{w}" fill="none"/>')
    def arrow(x,y,end,color):
        sign = 1 if end > x else -1
        line(x,y,end-9*sign,y,color,4)
        out.append(f'<path d="M{end} {y} l{-12*sign} -7 v14 Z" fill="{color}"/>')
    text(36,39,'WEATHER ORDER   /   AUTOMATIC DEFROST',14,SEA,700)
    text(36,78,'How much of one error cancels the other?',31,INK,700)
    text(36,109,'One direction measures both errors in the predicted change of surface normals.',19)
    line(36,132,1024,132)
    text(36,166,'A single projection',20,INK,700)
    text(36,194,'Illustrative signed components',15)
    for x in (54,100,238):
        line(x,215,x,352)
    arrow(54,234,238,SEA)
    text(250,240,'Forecast  +4',16,SEA,700)
    arrow(238,283,100,CLAY)
    text(250,289,'Material  −3',16,CLAY,700)
    arrow(54,332,100,INK)
    text(250,338,'Total  +1',16,INK,700)
    for x,v in ((54,0),(100,1),(238,4)):
        text(x,369,str(v),14,INK,400,'middle')
    text(36,411,'The smaller magnitude is 3.',17,INK,700)
    text(36,437,'Subtract twice that overlap from',16)
    text(36,460,'the sum of lengths to get 1.',16)
    line(385,154,385,475)
    text(412,166,'Across 512 synthetic nights',20,INK,700)
    text(412,194,'Two-second replay, 64 sites per night and a uniform direction',15)
    text(412,231,'Forecast and material',15,INK,700)
    text(652,231,'Opposing signs',15,INK,700,'middle')
    text(652,251,'Lower bound',14,INK,400,'middle')
    text(877,231,'Share of material error',15,INK,700,'middle')
    text(877,251,'Mean overlap / mean magnitude',14,INK,400,'middle')
    x0, scale = 756, 350
    for tick in (0, .25, .5):
        x = x0+scale*tick
        line(x,265,x,431,CLAY if tick == .5 else LIGHT)
        text(x,453,f'{100*tick:g}%',14,CLAY if tick == .5 else INK,400,'middle')
    for j, (model,material) in enumerate((('WeatherFlag','table'),('WeatherFlag','neural'),
                                        ('Combined','table'),('Combined','neural'))):
        _,interval,_,bound,tag = data['2',model,material]
        a,b = map(float,interval[1:-1].split(', '))
        assert round(100*a,2) == round(100*b,2) and b < .5 and tag == 'rises'
        label = 'Reading' if model == 'Combined' else 'No reading'
        y = 284+42*j
        text(412,y+5,label+' · '+material,16)
        text(652,y+5,'≥ '+bound,16,INK,700,'middle')
        line(x0,y,x0+scale*(a+b)/2,y,SEA,10)
        text(1014,y+5,f'{100*a:.2f}%',16,SEA,700,'end')
    line(36,486,1024,486)
    text(36,519,'All four shares fall below 50%, so the material change increases mean vector distance.',18,INK,700)
    text(36,548,'Both forecasts know weather order. The optional reading adds four bits of arrival frost. Bounds do not rank frequencies.',15)
    out.append('</svg>')
    result = '\n'.join(out)
    ET.fromstring(result)
    return result


if __name__ == '__main__':
    print(draw(Path(__file__).with_name('results.txt').read_text()))
