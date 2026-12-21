"""End-to-end invented records. No fitted storms are loaded."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
import sys
from types import SimpleNamespace
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

import numpy as np
import assign_score
from assign_check import unpack
from assign_figure import draw
from assign_report import build
from fixed_matrix import U


def main():
    # Only pair 30 contributes. Y at site 1 favors the lower weight and
    # X at site 0 favors the higher. Dropping pair 30 makes every mask a tie.
    blank = np.zeros((164,4,16,3),dtype=np.float64)
    blank[...,2] = 1
    high,low = blank.copy(),blank.copy()
    low[30,0,0] = (3,0,4)
    low[30,1,0] = (-3,0,4)
    high[30,0,1] = (0,3,4)
    high[30,1,1] = (0,-3,4)
    def observations():
        for tag,field in [('main',low),('both',high)]:
            yield tag,'byte',field,field
            yield tag,'continuous',blank,blank
    power = F((2*(3*U//5))**2,164*16*2*U**2)
    controls = {(f,g,i):((-power,power) if (f,g)==('byte','all') else (0,0))
                for f in ('byte','continuous') for g in ('all','omit30') for i in range(2)}
    text = StringIO()
    with patch.dict(sys.modules,{'score':SimpleNamespace(observations=observations)}), \
         patch.object(assign_score,'archive',return_value=controls), redirect_stdout(text):
        assign_score.main()
    data = unpack(text.getvalue())
    primary = data['byte','all']
    assert primary[0][-1]=='negative' and primary[-1][-1]=='positive'
    assert primary[8][-3:]==(255,1020,'mixed')
    assert all(row[-1]=='unresolved' for key,rows in data.items()
               if key!=('byte','all') for row in rows)
    assert build(data).count('| mixed |')==13
    assert len(fromstring(draw(data)).findall('.//{*}line'))==216
    print('PASS isolated pair, both controls, first mixed masks, omission and figure')


if __name__=='__main__':
    main()
