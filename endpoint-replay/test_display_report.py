from display_report import report

peaks = {(m,c):((.1,123,4,15,(9,1),(8,1)),.1) for m in (2,3,4) for c in (0,1)}
common = {k:(None,(.2,),(.3,),None) for k in peaks}
for status,detail,msg in [('fits',(2,4,{2:3,3:4,4:5}),'245,776 fewer'),
                          ('collision',(12,11,20,21,(2,4)),'interval is empty'),
                          ('capacity',45248,'exceeding 45,247')]:
    text = report((status,detail),peaks,common)
    assert msg in text and text.count('| All |')==2 and text.count('| 123 | 40 | 15 |')==6
    assert text.count('Below reachable bound' if status=='fits' else 'Untested')==8
    assert text.count('—')==(0 if status=='fits' else 8)
print('PASS feasible, empty interval and capacity report paths')
