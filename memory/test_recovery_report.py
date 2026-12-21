from stable_score import load,ROOT
from recovery_report import HERE,parse,audit,report


if __name__=='__main__':
    data = parse((HERE/'recovery.txt').read_text().splitlines())
    prior, = [s for s in (HERE/'changes.txt').read_text().splitlines() if s.startswith('31 ')]
    path = list(map(int,prior.split()[-1].split(',')))
    audit(*load(ROOT,512),path,data)
    assert report(data)==(HERE/'RecoveryResults.md').read_text()
