"""Recover an invented four-bit example, including exact ties and padding."""
from ordered import shape,encode,decode,independent

words = [1,4,4,9,12]
assert shape(5,4)==(1,17,3)
raw = encode(words,4)
assert raw==bytes.fromhex('299300')
assert decode(raw,5,4)==words==list(independent(raw,5,4))
assert [x//2+i for i,x in enumerate(words)]==[0,3,4,7,10]
assert (len(words)*4+7)//8==len(raw)
print('PASS alternating example, both 4s and whole-byte tie')
