from stable_score import load,ROOT
from slack_report import HERE,audit,parse,report


if __name__=='__main__':
    data = parse((HERE/'slack.txt').read_text().splitlines())
    audit(*load(ROOT,512),data)
    assert report(data)==(HERE/'SlackResults.md').read_text()
