from risk_evaluation import run
from risk_report import report

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(report(*run()))
