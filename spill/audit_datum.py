"""Compare all uncompressed map signs to the grouped forward calculation."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import datum
from audit_gate import independent as histories
from datum_reference import independent, replay, connected, WALL

HERE = Path(__file__).resolve().parent


def members(bits):
    assert 0<=bits<1<<360
    return {i for i in range(360) if bits>>i&1}


def check(result):
    data = histories()
    assert list(data)==datum.histories()
    rows = list(data.values())
    assert [(z,bool(s)) for z,s in map(datum.ledger,data)]==rows
    assert WALL==[(4*p[0]+p[1],4*q[0]+q[1]) for p,q in datum.WALL]
    for z in range(5):
        for v in (True,False):
            assert datum.reached(z,0,v)==connected(z,v,0)
            assert datum.reached(z,datum.ALL,v)==connected(z,v,0,True)
    by_map,site_all,site_any = independent(rows,datum.access)
    zones,always,possible,each_site,any_site,controls = result
    assert members(always)==set.intersection(*by_map.values())
    assert members(possible)==set.union(*by_map.values())
    assert list(map(members,each_site))==site_all
    assert list(map(members,any_site))==site_any
    low,high = replay(rows,0),replay(rows,0,True)
    assert high==replay(rows,datum.ALL)
    assert [list(map(members,c)) for c in controls]==[low,high]
    archive = (HERE/'gate.txt').read_text().splitlines()
    for key,old in [('all','all'),('positive','spill'),('zero','zero')]:
        bits,lo,u,hi,v = zones[key]
        selected = {i for i,(_,flag) in enumerate(rows)
                    if key=='all' or flag==(key=='positive')}
        assert selected==members(bits)
        found = [(len(selected&s),mask) for mask,s in by_map.items()]
        assert min(found)==(lo,u)
        assert min((-n,m) for n,m in found)==(-hi,v)
        for count,mask in ((lo,u),(hi,v)):
            sites = replay(rows,mask)
            hits = set.union(*sites)
            assert hits==by_map[mask] and len(hits&selected)==count
            assert all(a<=b<=c for a,b,c in zip(site_all,sites,site_any,strict=True))
        [values] = [line.split()[2:6] for line in archive
                    if line.startswith('opening_'+old+' final ')]
        assert list(map(int,values))==[len(selected&set.union(*low)),len(selected),
                                       sum(len(selected&s) for s in low),16*len(selected)]


def verify(result,lines):
    buf = StringIO()
    with redirect_stdout(buf):
        datum.report(result)
    assert buf.getvalue().splitlines()==lines
    # Recompute intersections at site and history level separately.
    zones,always,possible,each,anywhere,controls = result
    for i,(name,(eligible,lo,u,hi,v)) in enumerate(zones.items()):
        select = members(eligible)
        groups = [members(always),members(possible)-members(always),
                  select-members(possible)]
        n = [len(select&group) for group in groups]
        counts = [0,0,0]
        for j in select:
            for s in range(16):
                counts[0 if each[s]>>j&1 else 1 if anywhere[s]>>j&1 else 2] += 1
        assert lines[i+1].split()==[name,*map(str,[len(select),lo,u,hi,v,*n,*counts])]
        cells = [{(s,j) for s,row in enumerate(c) for j in select if row>>j&1}
                 for c in controls]
        hist = [{j for s,j in events} for events in cells]
        shapes = [len(w) for a,b in (hist,cells) for w in (a,b,a&b)]
        assert lines[i+5].split()==[name,*map(str,shapes)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    result = datum.summary()
    check(result)
    verify(result,(HERE/'datum.txt').read_text().splitlines())
    print('All 2^23 maps, both sign controls, strata, extremal witnesses and site partitions verified')
