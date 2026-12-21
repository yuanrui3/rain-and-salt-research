"""Invented area improvements, ties, centre losses and paired controls."""
from refine_table import MATERIALS,ORIGINS,parse
from test_refine_report import verify,draw,report


def fixture(sign):
    lines = []
    for m in MATERIALS:
        for x,y in ORIGINS:
            label = f'{m} {x} {y}'
            vals = [x-1,y-1,sign*(x+1),sign*(y+1)]
            ranks = ' '.join('win' if n<0 else 'loss' if n else 'tie' for n in vals)
            for mode in ('Original','Site'):
                lines.append(f'score {label} {mode} 0 1 1 1 1 1 1 1')
                lines.append(f'compare {label} {mode} {ranks}')
            nums = ' '.join(str(1+.0001*v) for v in vals)
            lines.append(f'score {label} Area 1 1 1 .95 {nums}')
    return lines


if __name__=='__main__':
    for sign in (-1,0,1):
        lines = fixture(sign)
        text = report(lines)
        verify(lines,draw(parse(lines)[0]),text)
        assert ('RefinePlan.md) passed.' in text)==(sign<0)
