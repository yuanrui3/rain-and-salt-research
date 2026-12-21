"""Portable triplet archive and a separate construction of the spatial lists."""
from fractions import Fraction as F
from hashlib import sha256
from math import isfinite
from pathlib import Path
from struct import pack
import sys

from angle_box import S
from integer_gap import collect_exact
from integer_grid import enclose
from integer_audit import verify
from integer_report import parse


def require(condition):
    if not condition:
        raise ValueError('inconsistent normal input')


def serialize(streams):
    require(len(streams)==3)
    lines = ['stream,branch,site,x,y,z']
    for label, field in zip(('reference','area','original'),streams,strict=True):
        require(len(field)==2)
        for index,branch in enumerate(field):
            require(len(branch)==221)
            for k, xyz in enumerate(branch):
                require(len(xyz)==3 and all(map(isfinite,xyz)) and xyz[2]>0)
                lines.append(','.join([label,str(index),str(k),*(float(t).hex() for t in xyz)]))
    return '\n'.join(lines)+'\n'


def deserialize(text, digest):
    lines = text.splitlines()
    require(len(lines)==1327)
    binary = bytearray()
    streams = []
    for j in range(3):
        branches = []
        for i in range(2):
            branch = []
            for k in range(221):
                row = lines[1+(2*j+i)*221+k].split(',')
                require(len(row)==6)
                xyz = tuple(map(float.fromhex,row[3:]))
                binary.extend(pack('<ddd',*xyz))
                branch.append(xyz)
            branches.append(branch)
        streams.append(branches)
    require(sha256(binary).hexdigest() == digest)
    require(serialize(streams)==text)
    return streams


def fields(streams,width):
    # Build signed lists branch by branch. Use explicit offsets from
    # the interior site index, independent of the matrix construction.
    require(width in (0,5))
    taps = [(0,256)] if width == 0 else [
        (-14,1), (-13,14), (-12,1), (-1,14), (0,196),
        (1,14), (12,1), (13,14), (14,1)]
    ref,x,y = streams
    def one(code,centre):
        normals, weights = [], []
        for values,sign in ((code[0],-1),(ref[0],1),(ref[1],-1),(code[1],1)):
            for offset,weight in taps:
                normals.append(values[centre+offset])
                weights.append(sign*weight/256)
        return normals,weights
    return [(one(x,k),one(y,k)) for k in range(221)
            if 0<k//13<16 and 0<k%13<12]


def replay(text, archive):
    data = parse(archive)
    streams = deserialize(text, archive.splitlines()[0].split()[1])
    for w, (count,index,guard,margin,low,high,decision) in data.items():
        pairs = fields(streams,int(w))
        require(len(pairs)==165)
        model = collect_exact(pairs)
        (a,b),size,atoms = model
        stored = next(line for line in archive.splitlines() if line.startswith('model '+w+' '))
        require(tuple(map(F,stored.split()[3:]))==(F(a,S),F(b,S),F(size,S)))
        require(count == len(atoms))
        result = enclose(model)
        require(result == (low,high,index,guard,margin))
        verify(pairs,model,result)
    print('PASS stored triplets, independent spatial lists and exact integer limits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    if sys.argv[1:] == ['--export']:
        from horizon_score import load_streams
        print(serialize(load_streams()),end='')
    elif not sys.argv[1:]:
        here = Path(__file__).resolve().parent
        replay((here/'integer_input.csv').read_text(),(here/'integer.txt').read_text())
    else:
        raise SystemExit('only --export or no option supported')
