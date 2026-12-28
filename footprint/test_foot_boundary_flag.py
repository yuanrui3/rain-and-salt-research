"""Lossless payload check and a counterexample to inferring equality from codes."""
from test_foot_boundary_refine import decode,info,ids,bad,redirect_stdout,StringIO
from foot_boundary_flag import compact,expand,setup,encode,main,HERE

assert __debug__
with redirect_stdout(StringIO()) as out:
    main()
assert out.getvalue()==(HERE/'foot-boundary-flag.txt').read_text()
for seed in range(201):
    data=setup(seed)
    base=data[0].astype('uint8').tobytes()
    full,n,ok=encode(data,2)
    packed=compact(base,full)
    assert packed==bytes([1])+full[166:] and len(packed)==1+n*96
    recovered=expand(base,packed)
    assert recovered==full and decode(base,ids,2,recovered)[:2]==(n,True)
    bad(base,ids,2,expand(base,packed[:-1]))

def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('Invalid flag record accepted')

# Synthetic scalar pairs in hundredths of a code step. Site 0 is retained.
kept=set(range(56))
raw=[(10000,10000)]*166
raw[0]=(9951,11249)
raw[110]=(10049,10751)
raw[60]=raw[61]=(9951,10049)
base=bytes(round(x/100) for pair in raw for x in pair)
flags=bytes(a==b for a,b in raw)
assert sum(flags)==162
fallback=compact(base,flags)
assert fallback[0]==0 and len(fallback)==165 and expand(base,fallback)==flags
reject(expand,base,fallback[:-1])
reject(compact,base,bytes([1])*166)
# Correct flags alone are insufficient. The decoder requires another pass.
bad(base,kept,2,flags)
# A false declaration with no refinement passes the numerical check.
assert decode(base,kept,2,expand(base,bytes([1])))[:2]==(0,True)
contrasts=[abs(a-b) for a,b in raw]
assert sum(contrasts[:110])*56>sum(contrasts[110:])*110
assert sum(contrasts[:56])>sum(contrasts[110:])
