from forecast_clock import evaluate,BUDGET
from clock_report import report

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(report(*evaluate(),BUDGET))
