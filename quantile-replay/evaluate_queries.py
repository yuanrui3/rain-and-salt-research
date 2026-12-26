"""Supply a forward-only decoder and a separately reconstructed reference."""
from pathlib import Path
import sys
from query_records import WIDTHS
from query_study import evaluate
from query_report import report

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'return-risk'))
from risk_evaluation import reconstruct,partitions
from weights_table import prepare
from probability import read
from check_risk_report import check,parse
from direct_query import constants,observer


def stream_index(words,raw):
    out = {t:{b:{} for b in WIDTHS} for t in (-2,-3,-4)}
    keys = [key for key,p,u,v in words]
    assert all(a<b for a,b in zip(keys,keys[1:]))
    for b in WIDTHS:
        for (i,m,k),value in zip(keys,read(raw[b],len(keys),b),strict=True):
            out[-m][b].setdefault(i,{})[k] = value
    return out


def run():
    prior = (ROOT/'return-risk/Results.md').read_text()
    check(prior)
    times = range(0,7201,10)
    callbacks = {t:observer(constants(t),times) for t in (-2,-3,-4)}
    trajectories = [reconstruct(m)[0] for m in (2,3,4)]
    edges,_ = partitions(trajectories)
    assert len(edges)==2219
    targets = {m:(cuts,steps) for m,(cuts,steps,_,_) in enumerate(trajectories,2)}
    chains = {-m:(rows,cuts) for m,(cuts,_,_,rows) in enumerate(trajectories,2)}
    words,raw,_ = prepare(edges,targets)
    assert len(words)==243031
    for b,row in zip(WIDTHS,parse(prior)[0][1:4],strict=True):
        assert row[0]==f'Bit {b}' and int(row[1])==len(raw[b])
    reference = stream_index(words,raw)
    del trajectories,words,targets
    return report(*evaluate(edges,callbacks,chains,reference,raw))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable checks')
    print(run())
