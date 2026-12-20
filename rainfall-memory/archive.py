"""Check a versioned rainfall archive locally without displaying measurements."""
from collections import Counter
from csv import reader
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import md5
from io import BytesIO, TextIOWrapper
from itertools import product
from pathlib import Path
import sys

HEADER = ("textural_classification,rainfall_simulation,rep,wavelength,reflectance,"
          "roughness_state,roughness_rep,T3D,HSD").split(",")
TEXTURES = {"L":"L", "LS":"LS", "SL":"SL",
            "LOAM":"L", "LOAMY SAND":"LS", "SANDY LOAM":"SL"}
CELLS = tuple(product(("L","LS","SL"), ("R1","R2","R3"), range(4,9)))
V1_TEXTURES = {"Loam (L)":"L", "Loamy sand (LS)":"LS", "Sandy loam (SL)":"SL"}
V1_STATES = {"1":"R1", "2":"R2", "3":"R3"}


def number(text):
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError("invalid decimal") from None
    if not value.is_finite():
        raise ValueError("missing or nonfinite measurement")
    return Fraction(value)


def collect(lines, *, version_one=False):
    cells = {key:set() for key in CELLS}
    count = 0
    records = reader(lines, strict=True)
    if next(records, None) != HEADER:
        raise ValueError("header")
    for record in records:
        if not record:
            continue
        if len(record) != len(HEADER):
            raise ValueError("row shape")
        event = number(record[1])
        if event.denominator != 1 or event < 0 or event > 8:
            raise ValueError("event")
        if event < 4:
            continue
        if version_one:
            # Only the two identifier spellings differ. No label guessing.
            key = (V1_TEXTURES.get(record[0]), V1_STATES.get(record[5]), int(event))
        else:
            key = (TEXTURES.get(record[0].strip().upper()), record[5].strip().upper(), int(event))
        if key not in cells:
            raise ValueError("texture or preparation")
        h, t = number(record[8]), number(record[7])
        if h < 0 or t < 1:
            raise ValueError("physical range")
        cells[key].add((h,t))
        if len(cells[key]) > 3:
            raise ValueError("more than three distinct pairs in a cell")
        count += 1
    if not all(cells.values()):
        raise ValueError("incomplete grid")
    return count, {key:tuple(sorted(points)) for key, points in cells.items()}


def checked(stream, size, expected):
    data = stream.read(size+1)
    if len(data) != size or md5(data).hexdigest() != expected:
        raise ValueError("archive length or checksum mismatch")
    return data


def read_archive(folder, *, version_one=True):
    with (folder/"rainfall_doses.csv").open("rb") as f:
        checked(f, 140, "db6dfdd6033bb64e3dd62f2a3dac5c74")
    with (folder/"soils_measurements.csv").open("rb") as f:
        data = checked(f, 108516576, "14034c926bd149aa94c6bdda3467a048")
    with TextIOWrapper(BytesIO(data), encoding="utf-8-sig", newline="") as f:
        return collect(f, version_one=version_one)


if __name__ == "__main__":
    if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2]!='--original'):
        raise SystemExit("Usage: python archive.py DIRECTORY [--original]")
    n, groups = read_archive(Path(sys.argv[1]), version_one=len(sys.argv)==2)
    print("selected rows", n)
    print("cell counts by number of distinct pairs", sorted(Counter(map(len,groups.values())).items()))
