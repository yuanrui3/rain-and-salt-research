from layout_report import charges,report

examples = [[(4,0),(5,4),(65535,5)],[(4,0),(5,3),(65535,5)],[(4,3),(5,2),(65535,8)]]
for n,table in enumerate(examples):
    stats = charges(table,16)
    text = report(3,16,stats)
    assert text.count('| Unordered |')==n
    assert '| Raw | 10 | 16 | 0 | 0.000% |' in text
    for name,size in stats.items():
        if size is not None:
            assert f'| {name} | {size} | {size+6} | {10-size} |' in text
print('PASS size accounting, non-savings and ineligible layouts')
