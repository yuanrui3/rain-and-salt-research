"""Summarize controls with the same support in every placement."""
from block_table import CASES


def diagnostic(data):
    src,normals,lights,_ = data
    assert set(src)==set(CASES)
    a = [sum(row[i] for row in src.values()) for i in range(4)]
    b = [sum(row[2][i] for row in normals.values()) for i in range(4)]
    rows = ['| Visit | Nonzero signals | Nonzero response errors | Maximum signal | Maximum error |',
            '|---|---:|---:|---:|---:|']
    for t in ('2','14','16'):
        base = [v[0] for (case,m,o,k),v in lights.items()
                if case[0]==t and m=='Chart' and o==(0,0)]
        error = [v[2] for (case,m,o,k),v in lights.items() if case[0]==t]
        assert len(base)==12 and len(error)==576
        rows.append(f'| {t} s | {sum(x>0 for x in base)}/12 | {sum(x>0 for x in error)}/576 | '
                    f'{max(base):.9g} | {max(error):.9g} |')
    return a,b,'\n'.join(rows)


def summary(data):
    a,b,table = diagnostic(data)
    def clip(counts):
        return ', '.join(map(str,counts))
    return ('At each control visit we counted positive RMS values before applying a tie tolerance. '
            'Signals include three materials and four measurement conditions. The response errors '
            'also span three representations and all 16 placements.\n\n'+table+
            '\n\nWe counted negative and zero light dot products, then negative and zero half-vector dot products, '
            f'in that order. Across the 15 uncompressed pairs the counts were {clip(a)}. '
            f'Across the 720 reconstructed pairs they were {clip(b)}. Clipped samples remained in the scores.')
