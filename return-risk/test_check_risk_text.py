from check_risk_text import phrases,verify
from test_risk_evaluation import text

p,g = phrases(text)
assert '8,870, 8,874 and 8,880' in p[0]
assert len(g)==2
paper = '**Average error at a fixed peak.** '+' '.join(p)
guide = '**Are extra weights worth storing?** '+' '.join(g)
verify(text,paper,guide)
count = 0
for i,items in enumerate((p,g)):
    for item in items:
        altered = item.replace('One bit','Four bits').replace('No tested','Every tested') if i else item.replace('8,870','8,871').replace('%',' points')
        for damage in ('',item+item,altered):
            pair = [paper,guide]
            pair[i] = pair[i].replace(item,damage,1)
            try:
                verify(text,*pair)
            except AssertionError:
                count += 1
            else:
                raise AssertionError('Corrupt summary accepted')
print('PASS',count,'altered, missing and duplicated summary sentences')
