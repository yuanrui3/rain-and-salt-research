"""Require both tables, including the earlier cuts, and preserve the stated denominator."""
from stable_table import parse,HERE


def check(doc,summary,material):
    fields,control,bounds = parse(summary,material)
    for text in (control,bounds,'all 512 nights','1,024 histories','explicit weather-order bit'):
        assert doc.count(text)==1
    assert len([line for line in doc.splitlines() if line.startswith('|')])==15
    for text in ('TITLE','FINDING','COMPONENTS','CONTROLS','DECISION','BOUNDS','INTERPRETATION'):
        assert text not in doc
    groups,largest,direct,chain,forced,rest,cuts,levels,bits,ok = fields
    assert (direct,chain,forced,ok)==(1,1,2,0)
    assert f'separated {rest} of 512 nights' in doc
    assert f'formed {groups} connected components' in doc
    assert f'largest contained {largest} histories' in doc
    assert f'{cuts} cuts were necessary and sufficient' in doc
    assert f'{levels} levels' in doc and bits==5 and 'primary test failed' in doc
    witness, = [r.split() for r in summary.splitlines() if r.startswith('control union ')]
    assert f'changed the code for {witness[2]} histories' in doc
    from decimal import Decimal as D
    for step in ('2','10'):
        row, = [r.split() for r in summary.splitlines() if r.startswith('floor '+step+' ')]
        assert D(row[3])>D(row[2])
        one,two,_ = [r.split() for r in material.splitlines() if r.startswith(step+' ')]
        assert all(D(two[i])>D(one[i]) for i in (2,3))
    return fields


if __name__=='__main__':
    text = (HERE/'StableResults.md').read_text()
    summary = (HERE/'stable.txt').read_text()
    material = (HERE/'stable_material.txt').read_text()
    check(text,summary,material)
    for x in ('1,024 histories','all 512 nights','| Uniform five bits','| Chain only','| All forced','510 of 512','563 connected','53 histories','27 cuts','28 levels','26 histories','primary test failed'):
        try:
            check(text.replace(x,'?'),summary,material)
        except AssertionError:
            continue
        raise AssertionError(x)
    print('PASS both tables and twelve mutations')
