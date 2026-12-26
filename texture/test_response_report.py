"""Invented score tables only. No model or surface data used."""
import numpy as np
from response_report import report
from response_study import (summarize,independent_layout,verify_inputs,signs,STEPS,
                            CHANNELS,ENCODINGS,TILES)
from response_loss import measure,expanded
from check_response import parse,article


def reject(fn,*args):
    try:
        fn(*args)
    except (AssertionError,ValueError,StopIteration,KeyError):
        return
    raise AssertionError('Bad input accepted')


def fixture():
    primary,secondary,baseline = {},{},{}
    for index,(step,channel) in enumerate((s,c) for s in STEPS for c in CHANNELS):
        for method in ENCODINGS:
            controls = []
            for j,tile in enumerate(TILES):
                k = step,channel,tile,method
                # The primary case has a pooled loss reduction despite a tie
                # on tile count. Other cases include equal and opposite means.
                factor = ((.25 if j<4 else 1.1),1.,1.2,(.5 if j<4 else 1.5))[index]
                scale = .125*(factor if method=='offset' else 1)
                p = np.array([0,1,-1,1]).reshape(1,1,4,1)*scale
                if channel=='normal':
                    p = np.concatenate([p,p*0,np.sqrt(1-p*p)],axis=-1)
                t = np.zeros_like(p)
                if channel=='normal':
                    t[...,2] = 1
                primary[k],secondary[k] = measure(p,t),expanded(p,t)
                baseline[k] = primary[k][:2]
                controls.append(baseline[k])
            baseline[step,channel,'mean',method] = np.mean(controls,axis=0)
    return primary,secondary,baseline


first,second,controls = fixture()
old = '\n'.join(f'{s} {c} {t} {m} {e} {i} {i-4*e}' for (s,c,t,m),(e,i) in controls.items())
text = report(summarize(first,second,controls))
out = parse(text,old)
assert out[2,'normal'][1:]==(4,4,'lower')
assert out[2,'roughness'][1:]==(0,0,'tie')
assert out[10,'normal'][1:]==(0,8,'higher')
assert out[10,'roughness'][1:]==(4,4,'higher')
assert 'Offset had lower' in article(text,old)
from response_text import verify as verify_text,paragraph
for sign,word in [(-1,'lower'),(0,'tied'),(1,'higher')]:
    a,b,base = fixture()
    src = 'full' if sign<=0 else 'offset'
    dst = 'offset' if sign<=0 else 'full'
    if sign==1:
        for table in (a,b,base):
            for tile in (*TILES,'mean'):
                k = 2,'normal',tile,src
                h = 2,'normal',tile,dst
                if k in table:
                    table[k],table[h] = table[h],table[k]
    if sign==0:
        for table in (a,b,base):
            for tile in (*TILES,'mean'):
                k = 2,'normal',tile,src
                if k in table:
                    table[2,'normal',tile,dst] = table[k]
    ref = '\n'.join(f'{s} {c} {t} {m} {e} {i} {i-4*e}' for (s,c,t,m),(e,i) in base.items())
    raw = report(summarize(a,b,base))
    prose = article(raw,ref)
    paper = paragraph(raw,ref)
    assert word in prose.splitlines()[2] and word in paper
    verify_text(raw,ref,prose,paper)
    for damaged in ['',paper+' Extra.',paper+'\n\n'+paper,paper.replace(word,'different')]:
        reject(verify_text,raw,ref,prose,damaged)
    reject(verify_text,raw,ref,prose.replace(word,'different'),paper)
for i in (1,2,3,25,26,27):
    for j in range(4,10):
        lines = text.splitlines()
        row = lines[i].split()
        row[j] = f'{float(row[j])+1e-5:+.17e}'
        lines[i] = ' '.join(row)
        reject(parse,'\n'.join(lines),old)
reject(parse,text.replace('4 0 4 lower','3 1 4 lower'),old)
reject(parse,text.replace('lower','higher'),old)
reject(parse,text+text,old)
reject(parse,text,old.replace('72814','other'))
bad = dict(second)
key = 2,'normal',TILES[0],'offset'
bad[key] = first[2,'normal',TILES[0],'full']
reject(summarize,first,bad,controls)
# Agreement in absolute tolerance cannot override a different sign decision.
a,b,ref = fixture()
key = 2,'roughness',TILES[3],'offset'
a[key] = a[key]+np.array([0,0,1.3e-12,1.3e-12,1.3e-12,1.3e-12])
b[key] = b[key]+np.array([0,0,.8e-12,.8e-12,.8e-12,.8e-12])
reject(summarize,a,b,ref)
tol = 1e-12
above = np.nextafter(tol,np.inf)
assert signs([-above,-tol,0,tol,above])==(-1,0,0,0,1)
f = np.arange(512*4,dtype=float).reshape(512,2,2)/2048
f[0,1,1] = .1
def interaction(x):
    return x[:,0,1]-x[:,0,0]-(x[:,1,1]-x[:,1,0])
verify_inputs(f,interaction)
reject(verify_inputs,f,lambda z:-interaction(z))
x = np.arange(32*11*3).reshape(32,11,3)
v = independent_layout(x,8,11)
for n in range(8):
    for site in range(11):
        for arm in range(4):
            assert np.array_equal(v[n,site,arm],x[4*n+arm,site])
print('PASS three pooled decisions, mixed tile directions, 36 value mutations, sign and order controls')

from response_study import match_arms
from json import dumps
records = []
for i in range(512):
    for j in range(2):
        weather = [[0]*5+[1-j],[0]*5+[j],[0]*6]
        records.append(dumps([i,'train',0,weather,[[0,*f[i,j]]]]))
match_arms(records,f)
both = f[:,::-1,::-1]
np.testing.assert_allclose(interaction(f),interaction(both),atol=1e-15)
verify_inputs(both,interaction)
for swapped in (both,f[:,::-1,:],f[:,:,::-1]):
    reject(match_arms,records,swapped)
print('PASS exact parked and idle labels, including interaction-preserving double reversal')
