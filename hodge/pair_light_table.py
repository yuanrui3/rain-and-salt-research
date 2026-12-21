"""Primary comparison and control with fixed display precision."""
from itertools import product
from pair_light_decisions import HERE, WIDTHS, GROUPS, parse, comparison


def table(data):
    yield '| Time | Lamps | Width | Signal | Endpoint Chart | Endpoint Linear | Response Chart | Response Linear | Response reduction |'
    yield '|---:|---|---|---:|---:|---:|---:|---:|---:|'
    for t,group,width in product((8,12),GROUPS,WIDTHS):
        baseline = data[t,'analytic','Chart',width,group]
        treatment = data[t,'analytic','Linear',width,group]
        assert baseline[0]==treatment[0]
        values = baseline[0],baseline[1],treatment[1],baseline[2],treatment[2]
        effect = 'undefined' if baseline[2]==0 else f'{100*(1-treatment[2]/baseline[2]):.2f}%'
        if baseline[2] and comparison(treatment[2],baseline[2])=='tie':
            effect = 'tie'
        name = 'Planar' if group=='plane' else 'Off-plane'
        area = 'Centre' if width==0 else '5 mm'
        yield f'| {t} s | {name} | {area} | '+' | '.join(f'{x*1000:.6f}' for x in values)+f' | {effect} |'


if __name__ == '__main__':
    for line in table(parse((HERE/'pair_light.txt').read_text().splitlines())[1]):
        print(line)
