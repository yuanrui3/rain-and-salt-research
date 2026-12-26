"""Full per-tile losses and pooled direction with the prior controls."""
from response_study import STEPS,CHANNELS,TILES,ENCODINGS,signs


def report(results):
    out = ['step channel tile method E I wet cold A S']
    for step in STEPS:
        for channel in CHANNELS:
            rows = results[step,channel]
            for tile in (*TILES,'mean'):
                for method in (*ENCODINGS,'difference'):
                    values = rows[tile,method]
                    out.append(f'{step} {channel} {tile} {method} '+' '.join(f'{z:+.17e}' for z in values))
            directions = [signs(rows[t,'difference'])[4] for t in TILES]
            pooled = signs(rows['mean','difference'])[4]
            counts = ' '.join(str(directions.count(j)) for j in (-1,0,1))
            out.append(f'counts {step} {channel} {counts} '+{-1:'lower',0:'tie',1:'higher'}[pooled])
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    from response_study import collect
    print(report(collect()),end='')
