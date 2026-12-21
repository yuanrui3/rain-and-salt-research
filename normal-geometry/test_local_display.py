from fractions import Fraction as F
from xml.etree.ElementTree import fromstring
from local_figure import draw
from local_table import endpoint


def main():
    for i in range(-100,101):
        q = F(i,7*10**20)
        lo,hi = [F(endpoint(q,k).replace('−','-'))/10**12 for k in (True,False)]
        assert lo<=q<=hi and hi-lo<=F(1,10**21)
    panels = [([(0,1)]*16,[F(0)]*16),([(1,0)]*16,[F(j-8,10**12) for j in range(16)])]
    for pair in [panels,[panels[0]]*2]:
        root = fromstring(draw(pair))
        dots = root.findall(".//{*}circle[@r='3.7']")
        assert len(dots)==32 and float(dots[0].attrib['cy'])==178
        assert len(root.findall(".//{*}line[@stroke-width='18']"))==(15 if pair==panels else 0)
    print('PASS outward intervals and synthetic plotting')


if __name__=='__main__':
    main()
