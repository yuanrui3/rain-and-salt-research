from stream_check import compare
from random import Random

rng = Random(19391)
checks = 0
for bits in (1,4,8):
    for n in range(1,161):
        keys = rng.sample([(i,m,k) for i in range(6) for m in (2,3,4)
                           for k in range(10)],n)
        codes = {k:rng.randrange(1<<bits) for k in keys}
        values = {-4:{},-3:{},-2:{}}
        for (i,m,k),v in codes.items():
            values[-m].setdefault(i,{})[k] = v
        word = sum(codes[k]*(2**bits)**j for j,k in enumerate(sorted(keys)))
        packed = word.to_bytes((n*bits+7)//8,'little')
        assert compare(values,bits,packed,n)==len(packed)
        for broken,count in [(packed,n+1),(packed[:-1],n),
                             (packed[:-1]+bytes([packed[-1]^128]),n)]:
            try:
                compare(values,bits,broken,count)
            except ArithmeticError:
                checks += 1
            else:
                raise AssertionError('Incorrect byte stream accepted')
print('PASS 480 joint streams and',checks,'corruptions including padding')
