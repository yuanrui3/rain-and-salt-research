"""Check the archived accounting and disclose library-dependent deltas."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from replay_control import main


def parse(text):
    rows = text.splitlines()
    assert len(rows)==21 and rows[-1].startswith('PASS ')
    sizes = {}
    inputs = {'parameters':4172,'whole':7616,'two':6266,'group164':7616,'group8':7616,'group1':7616}
    for line in rows[2:-1]:
        codec,label,total,index,count,saved = line.split()
        assert codec in ('zlib','bzip2','xz') and (codec,label) not in sizes
        assert int(total)+int(saved)==inputs[label]
        assert int(index)=={'group8':40,'group1':326}.get(label,0)
        assert int(count)=={'parameters':0,'group8':8,'group1':1}.get(label,164)
        sizes[codec,label] = int(total)
    assert len(sizes)==18
    return sizes


if __name__=='__main__':
    with redirect_stdout(StringIO()) as out:
        main()
    current = parse(out.getvalue())
    saved = parse(Path(__file__).with_name('replay-control.txt').read_text())
    assert min((v,k) for k,v in saved.items() if k[1]!='parameters')==(5692,('zlib','two'))
    assert saved['zlib','group8']-6266==55
    for k in sorted(saved):
        if saved[k]!=current[k]:
            print('Size difference',*k,saved[k],current[k])
    print('PASS archived and local accounting')
