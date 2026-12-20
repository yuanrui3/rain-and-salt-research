"""Optional second source audit. No original observations written to disk."""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import permutations
from math import prod
from pathlib import Path
import sys

from extract import DIGEST
from report import parse

HERE = Path(__file__).resolve().parent


def audit(data, text):
    assert len(data) == 1696782 and sha256(data).hexdigest() == DIGEST
    verify_rows(data, text, 679)


def verify_rows(data, text, n):
    reader = csv.reader(StringIO(data.decode('utf8')),strict=True)
    fields = (0,2,3,8,28,53)
    labels = next(reader)
    assert [labels[i] for i in fields] == ['index','soil_moisture','soil_temperature',
                                         '470','550','650']
    rows = [tuple(Decimal(r[i]) for i in fields) for r in reader]
    assert len(rows) == len(set(r[0] for r in rows)) == n
    def key(row, method):
        w,t = row[1:3]
        if method == 'integer':
            return int(w.to_integral_value(rounding='ROUND_HALF_UP'))
        return {'constant':None, 'reported':w, 'joint':(w,t)}[method]

    pairs = [(0,1),(0,2),(1,2)]
    triangles = [(0,1,2),(0,2,1)]
    for name, count, singles, blocks, cycle in parse(text,n):
        groups = defaultdict(list)
        for r in rows:
            assert r[1] >= 0
            groups[key(r,name)].append(r)
        assert len(groups) == count and sum(len(g)==1 for g in groups.values()) == singles
        computed = []
        winners = []
        for order,g in enumerate(groups.values()):
            maximum = {}
            origin = {}
            for j,k in permutations(range(3),2):
                vals = [(Q(r[3+j])/Q(r[3+k]),Q(r[0])) for r in g]
                maximum[j,k],origin[j,k] = max(vals,key=lambda item:item[0])
            def evaluate(nodes):
                links = list(zip(nodes[-1:]+nodes[:-1],nodes))
                return prod(maximum[e] for e in links)
            p,t = max(map(evaluate,pairs)),max(map(evaluate,triangles))
            if len(g)>1:
                computed.append((len(g),p,t))
            for position,nodes in enumerate(pairs+triangles):
                power = evaluate(nodes)**(6//len(nodes))
                winners.append((power,-position,-order,nodes,origin,maximum))
        assert computed == blocks
        _,_,_,nodes,origin,maximum = max(winners,key=lambda item:item[:3])
        nm = (470,550,650)
        expected = [(nm[j],nm[k],origin[j,k],maximum[j,k])
                    for j,k in zip(nodes,nodes[1:]+nodes[:1])]
        assert expected == cycle


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(sys.stdin.buffer.read(1696783),(HERE/'products.txt').read_text(encoding='ascii'))
    print('PASS pinned file, three wavelength columns, groups, products and source indices')
