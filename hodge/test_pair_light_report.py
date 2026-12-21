"""Verify printed claims, table, visual and control cases from the light records."""
from itertools import product
import xml.etree.ElementTree as ET
from pair_light_decisions import HERE, parse, report, WIDTHS, MATERIALS, GROUPS, LAMPS
from pair_light_table import table
from pair_light_figure import draw


def check(text, clips, data):
    def require(*claims):
        for s in claims:
            assert s in text, s
    assert list(table(data)) == [s for s in text.splitlines() if s.startswith('|')]
    assert len(data)==2100 and len(clips)==90 and not any(any(v) for v in clips.values())
    assert all(v[0]==v[2]==0 for k,v in data.items() if k[0] in (2,14,16))
    assert all(v[1]==0 for k,v in data.items() if k[0] in (14,16))
    peak = max(v[1] for k,v in data.items() if k[0]==2 and k[-1] in LAMPS)
    require(f'largest individual endpoint RMS error then was {peak:.6f}',
            'No incident or half-vector dot product was zero or negative.')
    delta = 1e-12
    wrong = []
    for m in MATERIALS:
        increased = []
        for w,g in product(WIDTHS,GROUPS):
            def get(name,t=8):
                return data[t,m,name,w,g]
            base = get('Chart')
            joint = get('Linear')
            assert base[2]-joint[2] > delta
            assert abs(joint[1]-base[1])>delta
            if joint[1] > base[1]:
                increased.append((w,g))
            assert max(abs(x-y) for x,y in zip(get('Chart',12),get('Linear',12))) <= delta
            assert 0 < 1 - base[2]/get('Separate')[2] < .0008
            assert get('Coupled')[2] < get('Separate')[2]-delta
            assert delta < joint[1]-get('Arc')[1] < 2.2e-8
            assert delta < get('Arc')[2]-joint[2] < 2.2e-8
        if m=='analytic':
            assert increased==[(5,'plane')]
        wrong.append(len(increased))
    assert wrong==[1,2,4]
    require('two of four for the table and four of four for the network',
            'less than 0.08%', 'below 2.2 × 10⁻⁸ RMS', 'in all twelve groups')
    cells = []
    for w in WIDTHS:
        for channel in (*GROUPS,*LAMPS):
            u,v = [data[8,'analytic',method,w,channel] for method in ('Chart','Linear')]
            assert v[2]+delta<u[2]
            if channel in GROUPS:
                cells.append(100*(1-v[2]/u[2]))
            if w==0 and channel=='plane':
                require(f'from {100*u[2]/u[0]:.2f}% to {100*v[2]/v[0]:.2f}%')
    require('all 12 lamps at each width',
            f'by {min(cells):.2f}% to {max(cells):.2f}% across the four primary comparisons',
            'does not establish a visible improvement')
    return f'by {min(cells):.2f}% to {max(cells):.2f}% across four combinations'


def main():
    clips,data = parse((HERE/'pair_light.txt').read_text().splitlines())
    text = (HERE/'PairLightResults.md').read_text()
    phrase = check(text,clips,data)
    expected = (HERE/'pair_light_decisions.txt').read_text().splitlines()
    assert list(report(clips,data))==expected
    assert expected[0]=='primary Linear Chart pass'
    assert sum(s.startswith('group ') for s in expected[1:])==241
    image = (HERE/'pair_light.svg').read_text()
    assert draw(data)+'\n'==image
    root = ET.fromstring(image)
    assert len(root.findall('.//{*}circle'))==28
    paper = HERE.parent/'PAPER.md'
    if not paper.exists():
        paper = HERE.parent/'Manuscript.md'
    paragraph, = [s for s in paper.read_text().splitlines() if '(hodge/PairLightResults.md)' in s]
    assert phrase in paragraph and 'endpoint error rose in all four' in paragraph
    for token in ('40.45%', '4.81%', '0.005727', 'less than 0.08%', 'all 12 lamps',
                  '2.2 × 10⁻⁸', 'four of four for the network', '2.141409'):
        try:
            check(text.replace(token,'?'),clips,data)
        except AssertionError:
            continue
        raise AssertionError('unchecked edit '+token)
    print('PASS primary and secondary claims, figure, 8 table rows and eight rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
