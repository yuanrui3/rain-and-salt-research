from transfer_report import HERE,parse,report
from transfer_replay import verify
from slack_report import parse as earlier


if __name__=='__main__':
    data = parse((HERE/'transfer.txt').read_text().splitlines())
    assert report(data)==(HERE/'TransferResults.md').read_text()
    verify(data,earlier((HERE/'slack.txt').read_text().splitlines()))
    paths,rows,joint,_,decision = data
    assert decision=='fail' and joint['middle'][6]<joint['upper'][6]
    for f in range(4):
        assert paths[f,'frost_min']==paths[f,'normal_min']==paths[f,'rough_min']
