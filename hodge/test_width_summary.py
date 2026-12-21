from fractions import Fraction as F
from width_score import describe
from width_table import ORIGINS,MATERIALS,GROUPS
from test_width_report import verify,draw,report,parse


def fixture(k):
    lines,prior = [],{}
    labels = {-1:'win',0:'tie',1:'loss'}
    for m in MATERIALS:
        for x,y in ORIGINS:
            p = ((1,-4),(1,-2),(-1,),(0,-1),(1,),(),(-1,1),(-1,4,-4))[(4*x+y+k)%8]
            def label(t):
                v = sum(c*t**j for j,c in enumerate(p))
                return labels[(v>0)-(v<0)]
            a,b = label(0),label(F(1,2))
            prior[m,(x,y),'Original'] = [a,a,b,b]
            for g in GROUPS:
                lines.append(' '.join(map(str,(m,x,y,g,a,a,b,b,*describe(p)))))
    return lines,prior


if __name__=='__main__':
    for k in (0,1):
        lines,prior = fixture(k)
        rows = parse(lines,prior)
        verify(lines,prior,draw(rows),report(rows))
