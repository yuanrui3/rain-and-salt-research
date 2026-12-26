"""Format checks, deliberate limits of local reads and independent inversion."""
from random import Random
import indexed
import uniform
from blocks import FROZEN,LAYOUTS,groups
from validate import validate


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('Invalid representation accepted')


rng = Random(7201)
checks = 0
for liquid in LAYOUTS:
    for tag,codec in [('indexed',indexed),('fixed',uniform)]:
        for invalid in (float(liquid),None,0,True,1234):
            reject(codec.write,[0],invalid)
            reject(codec.lookup,b'\1\0\0\0\0\0',0,invalid)
        for n in (0,1,31,32,33,63,64,65,511,512,513,544,545,1056):
            values = [rng.randrange(FROZEN+liquid) for _ in range(n)]
            stream = codec.write(values,liquid)
            assert validate(stream,liquid,tag)==n
            reject(validate,bytearray(stream),liquid,tag)
            reject(validate,stream[:-1],liquid,tag)
            reject(validate,stream+b'\0',liquid,tag)
            reject(validate,b'\xff'*4+stream[4:],liquid,tag)
            if n%32:
                reject(validate,stream[:-2]+b'\xff\xff',liquid,tag)
            if n>=32:
                h = 4 if tag=='fixed' else 4+4*((n//32+15)//16)
                w = uniform.WIDTH[liquid]
                reject(validate,stream[:h]+b'\xff'*w+stream[h+w:],liquid,tag)
            checks += 1

    # A range check on one returned rank cannot validate the whole directory.
    original = indexed.write([0]*512+[1]*32,liquid)
    altered = original[:8]+bytes(4)+original[12:]
    assert indexed.lookup(original,512,liquid)==1
    assert indexed.lookup(altered,512,liquid)==0
    reject(validate,altered,liquid,'indexed')
    reject(validate,original[:4]+b'\1\0\0\0'+original[8:],liquid,'indexed')
    # A mixed-range word encoding a uniform block is noncanonical.
    mix = next(g for g in groups(liquid) if g.kind=='mixed')
    duplicate = (32).to_bytes(4,'little')+bytes(4)+mix.start.to_bytes(mix.length,'big')
    reject(validate,duplicate,liquid,'indexed')
    # Valid substitutions remain valid, even after full validation.
    for layout,codec in [('fixed',uniform),('indexed',indexed)]:
        stream = codec.write([0]*33,liquid)
        changed = stream[:-2]+b'\1\0'
        assert validate(changed,liquid,layout)==33
        assert codec.lookup(changed,32,liquid)==1
print('PASS',checks,'archive boundaries, offset checks, noncanonical blocks and valid substitutions')

# Construct bytes independently of both writers. Check the entire tail domain.
for liquid,limit in ((2218,22507),(8082,28371),(30723,51012)):
    groups(liquid=liquid)
    try:
        groups(liquid=float(liquid))
    except ValueError:
        pass
    else:
        raise AssertionError('Keyword cache aliased an invalid table')
    for tag,codec in [('fixed',uniform),('indexed',indexed)]:
        for word in range(65536):
            raw = bytes((1,0,0,0,word%256,word//256))
            if word<limit:
                assert validate(raw,liquid,tag)==1
                assert codec.lookup(raw,0,liquid)==word
            else:
                reject(validate,raw,liquid,tag)
                reject(codec.lookup,raw,0,liquid)
print('PASS 393216 single-cell archives, all tail words, two formats, three tables')
