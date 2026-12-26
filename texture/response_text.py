"""Link the registered response comparison to the manuscript with its limits."""
from check_response import HERE,parse,article

TAG = '**Action response at the original block alignment.**'


def paragraph(raw,prior):
    rows,lower,higher,outcome = parse(raw,prior)[2,'normal']
    full,offset = (rows['mean',name][4] for name in ('full','offset'))
    change = rows['mean','difference'][4]
    direction = {'lower':'had lower pooled error','tie':'tied on pooled error','higher':'had higher pooled error'}[outcome]
    return (f'{TAG} For two-second normals, the [mean squared error of the defrost response](texture/ResponseResults.md) '
            f'was {full:.8e} for the full encoding and {offset:.8e} for the compact encoding. '
            f'The pooled difference was {change:+.8e} in unscaled squared units. '
            f'The compact method {direction}, with lower error on {lower} tiles, '
            f'a tie on {8-lower-higher} and higher error on {higher}. '
            'We averaged squared response errors across the two weather orders before comparing methods. '
            'This follow-up reuses the training nights and leaves the earlier interaction decision unchanged.')


def verify(raw,prior,report,paper):
    assert article(raw,prior)==report
    expected = paragraph(raw,prior)
    assert paper.count(TAG)==1
    assert paper[paper.index(TAG):].split('\n\n',1)[0].strip()==expected


if __name__=='__main__':
    verify((HERE/'response.txt').read_text(),(HERE/'replay.txt').read_text(),
           (HERE/'ResponseResults.md').read_text(),(HERE.parent/'PAPER.md').read_text())
    print('PASS exact article table, decision, counts and manuscript text')
